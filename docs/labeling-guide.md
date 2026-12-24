# Labeling Guide and Starter Test Set

Purpose: a small, reproducible, labeled set for evaluating OfferLens scorers (rule-based, TF-IDF + LR, LLM) against the same data.
Files: `data/labeled_template.csv` (empty schema), `data/labeled_starter.csv` (59 synthetic rows), `scripts/build_starter_set.py` (regenerates the starter CSV).

## 1. Read this first: limits of the starter set

- **All 59 starter rows are synthetic.** I wrote them by hand from patterns described in the README and in general public scam advisories. They are marked `source_type=synthetic` in every row.
- Synthetic rows are useful for smoke tests, for checking that the pipeline runs, and for debugging rules. They are **not** valid evidence of real-world performance. They share one author's style, so a model can learn that style instead of scam semantics.
- The set has 30 scam, 25 genuine and 4 `unclear` rows (excluded from scoring). 55 usable rows is too few for confidence intervals you can trust: with n=30 scams, a recall of 0.90 has a 95% interval of roughly 0.74 to 0.97. Report intervals, not just point values.
- Replace or supplement synthetic rows with real, redacted ones (section 6) before you quote any number in the README or a write-up.

## 2. Unit and label definitions

Unit: one offer text, as received (email body, WhatsApp message, SMS, pasted PDF text). One row = one message or letter.

| Label | Definition |
|---|---|
| `scam` | The sender's goal is to extract money, personal/financial data, or labor under false pretenses, **or** the text impersonates an organization it does not represent. |
| `genuine` | A real employer or institution offering a real role under normal terms, even if the offer is poor (low or no stipend, remote, rushed deadline). |
| `unclear` | Cannot be decided from the text and available verification. Kept in the file with `split=exclude`, never scored. |

Decide on **evidence about the sender**, not on whether the text looks sloppy. Sloppy grammar is a weak signal only: genuine small firms write badly, and scammers copy polished letters.

## 3. Verification before labeling (for real examples)

Label from the outside world where you can, not from your impression of the text:

1. Does the company exist, and does the domain in the sender address match its official website?
2. Is the role on the company's official careers page, or confirmed by the college placement cell?
3. Was a payment or sensitive data requested, and did the victim report a loss or confirm it with the company?
4. If you can't establish 1 to 3, label `unclear`.

Record the verification evidence in `notes` (e.g. "confirmed via TPO", "victim reported UPI loss"). Never rely on the scorer's own output to label.

## 4. Rules for edge cases

1. **Any payment required from the candidate before or as a condition of joining is `scam`** (registration, training, kit, security deposit, verification, laptop insurance). Refundable or adjustable fees count. Rationale: genuine employers do not charge candidates, and the README states this as the project's position. Note this is a policy choice, so log exceptions in `notes`.
2. **Paid training or courses that are openly sold as courses** (with no claim of being an offer) are out of scope: do not include them. If the text mixes "offer" and "course fee", label `scam` and mark it `hard`.
3. **Training-then-job schemes with a fee and a job guarantee**: label `unclear` unless verified (see starter row OL059).
4. **Company bears the cost** (background check, laptop provided, reimbursements to the intern) is `genuine`. Direction of money matters.
5. **Unpaid internships and low stipends** are not red flags by themselves.
6. **Messages that warn about scams** ("we never ask for money") are `genuine`. These are good hard negatives for keyword-based rules.
7. **Rejections and acknowledgements** can appear in the set as `genuine`, since the scorer will see them in practice. Keep them a small share.
8. **Messages without enough content to judge** ("Interview Saturday, WhatsApp us") are `unclear`.
9. **Impersonation**: a text using a real brand from a free-mail or lookalike domain is `scam` even if the role details are realistic.
10. **Data requests**: Aadhaar/PAN/bank details at application stage, and any request for OTP, card, UPI PIN, or crypto deposit are `scam` flags. Bank details for salary credit after joining through an HR system are not.

## 5. Red-flag codes (multi-label, optional but recommended)

These support per-flag error analysis. They describe features, not the label. Pipe-separated in `red_flags`.

| Code | Meaning |
|---|---|
| `FEE` | Payment demanded from the candidate |
| `URG` | Artificial urgency or scarcity ("only 5 seats", "expires tonight") |
| `CHAN` | Hiring done only via WhatsApp/Telegram or other unofficial channel |
| `EMAIL` | Free-mail or lookalike sender domain for a named company |
| `NOINT` | Selected without any interview or application |
| `UNREAL` | Pay far out of line with the work described |
| `VAGUE` | No concrete role, company, duties, or location |
| `CERT` | Mandatory kit or paid certificate |
| `DATA` | Asks for Aadhaar/PAN/bank/OTP/card/UPI details |
| `CHECK` | Cheque, equipment, or courier advance that requires money back |
| `GRAM` | Poor grammar or formatting (weak signal, record but don't weight) |

Genuine rows should have an empty `red_flags` cell. Where a genuine row contains a flag-like word (e.g. a warning notice), say so in `notes`.

## 6. CSV schema

See `data/labeled_template.csv`. Columns: `id, text, label, source_type, source_ref, channel, language, red_flags, difficulty, split, redaction_checked, labeler, notes`.

- `source_type`: `synthetic`, `public_dataset`, `public_web`, `student_submitted`. Always fill it. Synthetic rows must never be mixed in silently.
- `source_ref`: dataset name and row id, URL and access date, or "student submission (consented)". Leave nothing blank for non-synthetic rows.
- `difficulty`: `easy` (obvious cue), `medium`, `hard` (polished scam or scam-vocabulary genuine text). Report metrics by difficulty.
- `split`: `dev` for rule/prompt tuning, `test` for the final report, `exclude` for unclear. Assign the split **once**, by random seed, before looking at model errors, and never tune on `test`. Split by source or template family where possible: near-duplicate messages across dev and test leak.
- `redaction_checked`: `yes` only after a second person or a regex pass confirmed no personal data.

### Redaction tokens

`[NAME] [PHONE] [EMAIL] [LINK] [COMPANY] [BIG_BRAND_NAME] [DATE] [CITY] [ACCOUNT] [HANDLE] [NUMBER] [UNIVERSITY]`. Keep the **domain type** when it is the signal (e.g. `gmail.com`, `outlook.com`) and replace the local part. Replace real company names with `[COMPANY]` for private submissions; for scams impersonating a brand use `[BIG_BRAND_NAME]`. Do not store raw screenshots in the repo (the README already commits to this).

### Process checklist

1. Two labelers independently label the same 30+ rows; compute Cohen's kappa and discuss disagreements. Update this guide with each resolved disagreement.
2. Target class balance near 50/50 for the test split so metrics are readable, but report the real-world prevalence assumption separately (a deployed tool will see a different mix).
3. Check for duplicates and template reuse (scam texts are often forwarded verbatim).

## 7. Where to get real examples (verify each before relying on it)

I could not browse or confirm these in this session, so treat every item below as a lead to check, not a citation. I have not recorded any version, size, or licence terms; look those up at the source.

**Scam / fraudulent postings (non-Indian, mostly job ads)**
- **EMSCAD (Employment Scam Aegean Dataset)**, University of the Aegean. Widely mirrored on Kaggle as a "Real / Fake Job Posting Prediction" dataset. It is job ads rather than offer letters, and older, which the README already flags as a distribution-shift question. Check the original paper's citation and the licence on the page you download from.
- Other Kaggle or Hugging Face fake-job-posting datasets exist; many are re-uploads of EMSCAD, so check provenance before using them as independent data.

**Genuine examples**
- Company career pages and official internship portals publish role descriptions and sometimes sample terms. These are postings, not letters.
- Your own college's Training and Placement Cell, and consenting classmates, are the best realistic source for genuine Indian offer letters (redact first).
- University or government internship scheme pages that publish allotment-letter formats, where the licence allows reuse.

**Indian scam examples (the gap named in the README)**
- Student submissions via the repo's issue process (needs a consent line and redaction, see section 8).
- Scam awareness material from the AICTE, UGC, college placement cells, the Indian Cyber Crime Coordination Centre (cybercrime.gov.in), and the CERT-In and police advisories. These may reproduce example messages, but check the page for what is actually quoted and whether you may reuse it.
- Social-media posts by victims. Treat as `public_web`, redact, record URL and access date, and consider whether reposting is appropriate; prefer asking the poster.

## 8. Ethics and data handling

- Get explicit consent for student-submitted messages and say how they are used. Redact before the text touches the repository, including in Issues (ask contributors to redact before posting).
- Do not publish live scam phone numbers, payment handles, or links; redact them.
- Don't put real company names in a scam row unless the company is publicly named in an official advisory. Defamation risk is real; use `[BIG_BRAND_NAME]`.
- Check the institution's research-data and ethics policy before collecting from students.

## 9. Evaluation notes for the scorer

- Primary metric is scam recall, per the README, but report precision and the false-positive rate on genuine rows as well. A detector that flags everything has recall 1.0.
- Report by `difficulty` and by `channel` and `language` (Hinglish is where TF-IDF baselines trained on English data are likely to fail; test that hypothesis rather than assuming it).
- Keep a rule-only baseline, such as "contains FEE keyword", in every table. If an ML model barely beats it, the dataset may be too easy.
- Test for leakage: synthetic rows written in matched pairs (scam/genuine counterparts, e.g. OL005 and OL041) may inflate scores if the pair splits across dev and test. Keep pairs together.
- Do error analysis on false negatives first, and feed each failure type back into the guide.
