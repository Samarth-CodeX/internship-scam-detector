"""PLACEHOLDER scorer: simple keyword rules.

To be replaced by the real rule set / ML model. Keep the interface
`score(text) -> ScoreResult` stable so the API and UI don't change.
All weights and band thresholds below are GUESSES, not validated on data.
"""
import re
from dataclasses import dataclass, field

# (id, regex, weight, explanation)  -- weights are guesses
RULES = [
    ("fee_request", r"\b(registration|training|onboarding|security|processing|kit|refundable)\s+(fee|deposit|charges?)\b|\bpay\s+(rs\.?|inr|₹)?\s*\d+|₹\s?\d+\s*(fee|deposit)",
     40, "Asks you to pay money (fee/deposit). Genuine internships do not charge candidates."),
    ("messaging_channel", r"\b(whatsapp|telegram)\b",
     20, "Uses WhatsApp/Telegram for hiring communication."),
    ("free_email", r"@(gmail|yahoo|outlook|hotmail|rediffmail)\.(com|in)\b",
     20, "Contact is a free personal email, not a company domain."),
    ("urgency", r"\b(urgent(ly)?|immediately|within\s+\d+\s*(hours?|hrs?)|limited\s+(seats|slots)|last\s+date\s+today|hurry)\b",
     15, "Pressure/urgency language."),
    ("no_interview", r"\b(no\s+interview|without\s+(an\s+)?interview|directly\s+selected|you\s+are\s+(already\s+)?selected)\b",
     20, "Selection claimed without any interview or process."),
    ("unrealistic_pay", r"(₹|rs\.?|inr)\s?\d{2,3},?\d{3}\s*(/|per)\s*(month|week|day)|\bearn\s+(up\s+to\s+)?(₹|rs\.?)",
     15, "Unusually high or guaranteed earnings."),
    ("wfh_easy", r"\bwork\s+from\s+home\b.*\b(no\s+experience|part[\s-]?time|easy)\b|\bno\s+experience\s+(needed|required)\b",
     10, "'Easy' work-from-home with no experience required."),
    ("sensitive_docs", r"\b(aadhaar|aadhar|pan\s+card|bank\s+(account|details)|otp|password)\b",
     25, "Asks for sensitive documents or credentials up front."),
]
# Guess thresholds: <25 low, <55 medium, else high
BANDS = [(25, "Low"), (55, "Medium"), (10**9, "High")]


@dataclass
class ScoreResult:
    score: int
    band: str
    red_flags: list = field(default_factory=list)


def score(text: str) -> ScoreResult:
    flags, total = [], 0
    for rid, pattern, weight, why in RULES:
        m = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
        if m:
            total += weight
            flags.append({"id": rid, "message": why, "evidence": m.group(0)[:80]})
    total = min(total, 100)
    band = next(b for limit, b in BANDS if total < limit)
    return ScoreResult(total, band, flags)
