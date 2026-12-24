"""Rule-based red-flag scorer for pasted internship offer letter text.

This is the *baseline* from the OfferLens roadmap. It never returns a "Safe"
verdict: the lowest band is "Low concern", and every result carries a
verify-with-the-company note.

Items marked GUESS are unvalidated design choices (weights, thresholds, word
lists). They should be tuned against labelled examples, not trusted as-is.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

VERIFY_NOTE = (
    "This is an automated, rule-based check and cannot confirm an offer is genuine. "
    "Always verify with the company: find its official website yourself (do not use "
    "links from the letter), contact HR through the official channel, and never pay "
    "money to get an internship."
)

# GUESS: weights and band cut-offs are hand-picked, not fitted to data.
BAND_MEDIUM_MIN = 2
BAND_HIGH_MIN = 5

# GUESS: INR/month above which an intern stipend is suspicious.
STIPEND_SUSPICIOUS_INR = 30_000

# GUESS: provider list is not exhaustive.
FREE_MAIL_DOMAINS = {
    "gmail.com", "googlemail.com", "yahoo.com", "yahoo.in", "yahoo.co.in",
    "outlook.com", "hotmail.com", "live.com", "rediffmail.com", "aol.com",
    "proton.me", "protonmail.com", "icloud.com", "mail.com", "ymail.com",
}

_MONEY = r"(?:₹|rs\.?|inr)\s*[\d,]+(?:\.\d+)?\s*(?:/-)?"
_FEE_WORDS = (
    r"(?:registration|processing|training|onboarding|security|refundable|kit|"
    r"verification|admin(?:istrative)?|certificate|laptop|id[- ]card|joining)?\s*"
    r"(?:fee|fees|deposit|charges?|amount)"
)
_FEE_PATTERNS = [
    re.compile(rf"\b(?:pay|deposit|transfer|send|remit)\b[^.\n]{{0,60}}{_MONEY}", re.I),
    re.compile(rf"{_MONEY}[^.\n]{{0,40}}\b{_FEE_WORDS}", re.I),
    re.compile(rf"\b(?:registration|processing|training|onboarding|security|refundable|"
               rf"joining|kit|verification)\s+(?:fee|fees|deposit|charges?)\b", re.I),
    re.compile(r"\b(?:upi|paytm|phonepe|gpay|google pay)\b[^.\n]{0,60}\b(?:pay|fee|deposit|send)\b", re.I),
]
_FEE_NEGATION = re.compile(
    r"\b(?:no|zero|without)\s+(?:registration\s+|joining\s+|any\s+)?(?:fee|fees|charges?|deposit|payment)\b|"
    r"\bnot\s+(?:ask|charge|require)", re.I)

_CHAT_RE = re.compile(r"\b(telegram|whats\s?app|wa\.me|t\.me)\b", re.I)
_CHAT_ONLY_RE = re.compile(
    r"\b(?:only|exclusively|join|contact|message|dm|reach)\b[^.\n]{0,50}\b(?:telegram|whats\s?app)\b|"
    r"\b(?:telegram|whats\s?app)\b[^.\n]{0,50}\b(?:only|group|channel|number)\b", re.I)

_URGENCY_RE = re.compile(
    r"\b(?:urgent(?:ly)?|immediately|immediate joining|asap|act now|hurry|limited seats?|"
    r"last (?:date|chance)|within\s+\d+\s*(?:hours?|hrs?|days?)|today only|"
    r"offer (?:will )?expires?|respond (?:now|today)|confirm (?:today|immediately))\b", re.I)

# GUESS: word list for "an interview/selection process was mentioned".
_INTERVIEW_RE = re.compile(
    r"\b(?:interview|assessment|screening|aptitude test|technical round|hr round|"
    r"selection process|shortlist(?:ed)? after)\b", re.I)
_OFFER_RE = re.compile(r"\b(?:offer|selected|congratulations|appointment|internship|joining)\b", re.I)

_EMAIL_RE = re.compile(r"[\w.+-]+@([\w-]+(?:\.[\w-]+)+)", re.I)

_STIPEND_CTX = re.compile(r"\b(?:stipend|salary|ctc|pay(?:out)?|remuneration|earn(?:ings)?|income)\b", re.I)
_AMOUNT_RE = re.compile(
    r"(?:₹|rs\.?|inr)?\s*(\d[\d,]*(?:\.\d+)?)\s*(k|lakhs?|lacs?|l)?\b(?:\s*/-)?", re.I)
_PERIOD_RE = re.compile(r"(per|/|a|each)\s*(month|mo|week|day|year|annum)|monthly|weekly|daily|p\.?m\.?\b|per annum|lpa", re.I)


@dataclass(frozen=True)
class Flag:
    code: str
    description: str
    weight: int
    evidence: str


@dataclass
class ScoreResult:
    band: str  # "Low", "Medium" or "High" (never "Safe")
    score: int
    flags: list[Flag] = field(default_factory=list)
    note: str = VERIFY_NOTE

    def summary(self) -> str:
        lines = [f"Concern level: {self.band} (score {self.score})"]
        if self.flags:
            lines.append("Matched red flags:")
            lines += [f"  - {f.description} [{f.evidence!r}]" for f in self.flags]
        else:
            lines.append("No red flags matched. This does not mean the offer is genuine.")
        lines.append(self.note)
        return "\n".join(lines)


def _snip(text: str, limit: int = 80) -> str:
    text = " ".join(text.split())
    return text if len(text) <= limit else text[: limit - 1] + "…"


def _check_fee(text: str) -> Flag | None:
    for pat in _FEE_PATTERNS:
        for m in pat.finditer(text):
            ctx = text[max(0, m.start() - 40): m.end() + 10]
            if _FEE_NEGATION.search(ctx):
                continue
            return Flag("fee_request", "Asks for a fee or deposit", 5, _snip(m.group(0)))
    return None


def _check_chat(text: str) -> Flag | None:
    m = _CHAT_RE.search(text)
    if not m:
        return None
    strong = _CHAT_ONLY_RE.search(text)
    weight = 3 if strong else 2  # GUESS
    return Flag("chat_app_contact", "Contact via Telegram/WhatsApp", weight,
                _snip((strong or m).group(0)))


def _check_free_mail(text: str) -> Flag | None:
    for m in _EMAIL_RE.finditer(text):
        if m.group(1).lower() in FREE_MAIL_DOMAINS:
            return Flag("free_mail_sender", "Free-mail address used instead of a company domain",
                        2, m.group(0))
    return None


def _check_urgency(text: str) -> Flag | None:
    hits = {m.group(0).lower() for m in _URGENCY_RE.finditer(text)}
    if not hits:
        return None
    weight = 2 if len(hits) >= 2 else 1  # GUESS
    return Flag("urgency", "Urgency / pressure language", weight, ", ".join(sorted(hits)))


def _check_no_interview(text: str) -> Flag | None:
    if _INTERVIEW_RE.search(text) or not _OFFER_RE.search(text):
        return None
    return Flag("no_interview", "No interview or selection process mentioned", 1,
                "no interview/assessment wording found")


def _check_stipend(text: str) -> Flag | None:
    for ctx in _STIPEND_CTX.finditer(text):
        window = text[ctx.start(): ctx.end() + 80]
        for m in _AMOUNT_RE.finditer(window):
            raw = float(m.group(1).replace(",", ""))
            unit = (m.group(2) or "").lower()
            if unit == "k":
                raw *= 1_000
            elif unit:
                raw *= 100_000
            has_currency = bool(re.search(r"₹|rs\.?|inr", m.group(0), re.I))
            if not (has_currency or unit or raw >= 1000):
                continue
            period = _PERIOD_RE.search(window[m.end():m.end() + 25])
            period_txt = period.group(0).lower() if period else ""
            # GUESS: normalise to monthly; amounts with no period are assumed monthly.
            if "week" in period_txt:
                monthly = raw * 4
            elif "day" in period_txt or "daily" in period_txt:
                monthly = raw * 26
            elif any(x in period_txt for x in ("year", "annum", "lpa")):
                monthly = raw / 12
            else:
                monthly = raw
            if monthly > STIPEND_SUSPICIOUS_INR:
                return Flag("unrealistic_stipend",
                            f"Stipend looks unusually high for an internship (> ₹{STIPEND_SUSPICIOUS_INR:,}/month)",
                            2, _snip(window))
    return None


_CHECKS = (_check_fee, _check_chat, _check_free_mail, _check_urgency,
           _check_no_interview, _check_stipend)


def score_offer(text: str) -> ScoreResult:
    """Score pasted offer text. Returns a Low/Medium/High concern band plus flags."""
    flags = [f for check in _CHECKS if (f := check(text or ""))]
    score = sum(f.weight for f in flags)
    band = "High" if score >= BAND_HIGH_MIN else "Medium" if score >= BAND_MEDIUM_MIN else "Low"
    return ScoreResult(band=band, score=score, flags=flags)


def main(argv: list[str] | None = None) -> int:
    import sys
    data = sys.stdin.read() if not argv else " ".join(argv)
    print(score_offer(data).summary())
    return 0


if __name__ == "__main__":
    raise SystemExit(main(__import__("sys").argv[1:]))
