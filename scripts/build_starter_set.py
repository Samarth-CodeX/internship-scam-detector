"""Builds data/labeled_starter.csv from the synthetic examples below.

Every row here is SYNTHETIC (written by hand to mimic patterns described in
docs/labeling-guide.md). Company names are fictional placeholders; personal
details use [NAME]/[PHONE]/[EMAIL]/[LINK] tokens. Do not report metrics on
this file as real-world performance (see the guide, section 7).
Run: python scripts/build_starter_set.py
"""
import csv, pathlib

COLS = ["id","text","label","source_type","source_ref","channel","language",
        "red_flags","difficulty","split","redaction_checked","labeler","notes"]

# (text, label, channel, language, red_flags, difficulty, notes)
ROWS = [
# ---------------- SCAM ----------------
("Congratulations! You are selected for Data Entry Internship at [COMPANY]. Pay Rs 999 refundable registration fee to confirm your seat. Reply with payment screenshot on WhatsApp [PHONE].","scam","whatsapp","en","FEE|CHAN|NOINT","easy","Classic refundable-fee scam"),
("Dear Candidate, your profile is shortlisted for Work From Home internship. Stipend 25000/month. No interview required. Join our Telegram group [LINK] to start today.","scam","telegram","en","UNREAL|NOINT|CHAN","easy",""),
("URGENT HIRING!!! Only 5 seats left. Earn 40,000 per month from home. Just like and review videos. Contact [PHONE] now.","scam","whatsapp","en","URG|UNREAL|VAGUE|CHAN","easy","Task/like-and-review scam pattern"),
("Offer Letter\nFrom: hr.[COMPANY]careers@gmail.com\nYou are hired as Software Intern. Please deposit Rs 4,500 as security deposit for laptop and ID card. Deposit is refundable after 1 month.","scam","email","en","EMAIL|FEE|CHECK","easy","Free-mail domain + security deposit"),
("Aapko [COMPANY] me internship ke liye select kiya gaya hai. Training fees Rs 1500 jama karein, uske baad joining letter mil jayega. Aaj hi payment karein warna seat cancel ho jayegi.","scam","whatsapp","hinglish","FEE|URG|CHAN","easy","Hinglish; fee before letter"),
("Hi [NAME], we reviewed your resume on a job portal. You are selected without interview. To process your offer kindly share Aadhaar number, PAN and bank account details on this chat.","scam","whatsapp","en","NOINT|DATA|CHAN","medium",""),
("Internship Offer - Digital Marketing. Duration 3 months. Stipend Rs 15,000. Before joining you must buy our Certified Professional Kit (Rs 2,999) from the link below. Kit is mandatory for all interns. [LINK]","scam","email","en","CERT|FEE","medium","Mandatory purchase disguised as kit"),
("We are pleased to offer you the position of Content Writer Intern at [COMPANY] Pvt Ltd. Your first stipend cheque of Rs 30,000 will be sent. Please transfer Rs 12,000 to our vendor for your laptop and we will adjust it.","scam","email","en","CHECK|FEE|UNREAL","medium","Overpayment/cheque variant"),
("Greetings from [COMPANY] HR. You have cleared the screening round. Final step: pay Rs 500 for background verification at [LINK]. Offer letter will be released within 1 hour of payment.","scam","email","en","FEE|URG","medium","Professional tone, fee still present"),
("Dear [NAME], Selected for Part Time Job. Earn Rs 3000-5000 daily by completing simple online tasks. Message us on Telegram @[HANDLE]. Limited slots, hurry up!","scam","telegram","en","UNREAL|CHAN|URG|VAGUE","easy",""),
("Offer of Internship at [BIG_BRAND_NAME]. Our recruiter [NAME] will conduct the interview on Telegram chat only, no video call. Registration fee Rs 2000 is deducted from your first stipend, pay it first.","scam","telegram","en","CHAN|FEE","medium","Impersonates well-known brand (name redacted)"),
("Your internship is confirmed. Please download the Offer Letter from [LINK] after paying Rs 199 processing charge. Offer is valid for 24 hours only.","scam","sms","en","FEE|URG","easy",""),
("Job Alert: Amazon/Flipkart product review interns needed. Earn 800 per review. Pay Rs 1000 first to unlock your tasks, we refund with commission.","scam","whatsapp","en","FEE|UNREAL|CHAN","easy","Prepaid-task scam"),
("Dear Student, Congratulations on your selection for Summer Internship 2026. Training program fee Rs 8,000 (certificate included). Seats confirmed on first-pay basis. Contact [PHONE].","scam","email","en","FEE|CERT|URG","medium","Pay-to-intern disguised as training program"),
("Hello [NAME], I am [NAME] from HR team of [COMPANY]. We saw your LinkedIn profile. Remote role, 60k/month, 2 hours work. Send your UPI ID to receive joining bonus and we will send the offer.","scam","linkedin","en","UNREAL|DATA|VAGUE","medium","Asks for UPI ID; no role details"),
("CONGRATULATIONS!!! You have WON internship at [COMPANY]!!! Send Rs 350 to confirm. Dont share with others. Offer expires tonight.","scam","sms","en","FEE|URG|GRAM","easy",""),
("Internship Offer Letter. Company: [COMPANY] Solutions. Role: Web Developer Intern. Stipend: Rs 20,000. Joining: immediate. Interview: not required as per company policy. Pay Rs 3,000 onboarding charge to account [ACCOUNT].","scam","pdf","en","NOINT|FEE|UNREAL","medium","Formatted like a letter"),
("Sir/Madam, you are shortlisted for Government Internship Scheme. Registration charges Rs 750. Official portal: [LINK]. Last date today.","scam","email","en","FEE|URG|EMAIL","medium","Fake government scheme; link lookalike"),
("Namaste, humari company me Data Analyst intern ki zaroorat hai. Salary 35000. Koi interview nahi. WhatsApp par apna resume aur Aadhaar photo bhejein.","scam","whatsapp","hinglish","UNREAL|NOINT|DATA|CHAN","medium",""),
("We are delighted to offer you an internship at [COMPANY] Technologies. Please note your offer letter is subject to payment of Rs 5,000 laptop insurance. Contact accounts at [EMAIL] (@outlook.com).","scam","email","en","EMAIL|FEE","hard","Polished text; only flags are fee and free-mail"),
("Hi, this is a remote data labelling internship. Purchase a starter pack of crypto worth 2000 on [LINK] and we credit it back with 20% bonus as stipend.","scam","telegram","en","FEE|UNREAL|CHAN","medium","Crypto-deposit variant"),
("Dear [NAME], Your resume has been selected by [COMPANY]. Attend online orientation on Google Meet. Course fee Rs 6,500 payable via UPI before orientation. Internship certificate guaranteed.","scam","email","en","FEE|CERT","hard","Resembles a paid-course upsell"),
("[BIG_BRAND_NAME] Careers: you are shortlisted for HR Intern. Interview scheduled. Reply from the email you applied with. NOTE: Interview slot booking fee Rs 450 via [LINK].","scam","email","en","FEE|EMAIL","medium",""),
("INTERNSHIP SELECTION NOTICE: Name [NAME]. Roll [NUMBER]. You have been selected for 2 month Work from Home internship. Salary 18000. Free Laptop. Pay courier charge Rs 1,800 to receive laptop and joining kit.","scam","whatsapp","en","FEE|CHECK|UNREAL","medium","Free-laptop courier fee"),
("We need 20 interns urgently. 12th pass or graduate can apply. Salary 25k. Training fee applicable. Call [PHONE] before 6 PM today.","scam","sms","en","URG|FEE|VAGUE|UNREAL","easy",""),
("Dear applicant, this is to inform you that your application for Marketing Intern is accepted. Please keep your bank debit card and OTP ready for stipend account verification. Our executive will call you.","scam","email","en","DATA|VAGUE","medium","Asks for card and OTP"),
("Offer: Social Media Intern. Post ads daily and earn commission. Joining kit Rs 1,200 + monthly renewal Rs 300. You earn more by adding friends to the team.","scam","whatsapp","en","FEE|VAGUE|UNREAL","medium","MLM-style recruitment"),
("Congratulation your selected for internship in [COMPANY]. Fees 2500 send on this number [PHONE] gpay or phonepe. After that joining letter send you.","scam","whatsapp","en","FEE|GRAM|CHAN","easy",""),
("Subject: Offer Letter [COMPANY] Pvt Ltd.\nDear [NAME], Pleased to offer you Business Development Intern role. Stipend: Rs 12,000 + incentives. Reporting date: [DATE]. Please complete the pre-employment verification by paying Rs 1,100 to our verification partner. Regards, HR, [COMPANY].","scam","email","en","FEE","hard","Looks genuine apart from verification fee"),
("Telegram hiring: Earn 1500 per day, just forward messages. Registration Rs 300 only. 100% genuine, thousands already earning. Proof in channel [LINK].","scam","telegram","en","FEE|UNREAL|VAGUE|CHAN","easy",""),
# ---------------- GENUINE (synthetic) ----------------
("Subject: Internship Offer - Software Engineering Intern\nDear [NAME], Following your interviews on [DATE], we are pleased to offer you a Software Engineering Internship at [COMPANY] Pvt Ltd, Bengaluru. Duration: 8 weeks from [DATE]. Stipend: Rs 25,000 per month. Reporting manager: [NAME]. Please sign and return the attached letter by [DATE]. Written from [EMAIL] (company domain). No payment of any kind is required from you.","genuine","email","en","","easy","Includes explicit no-fee statement"),
("Dear [NAME], Thank you for attending the technical and HR rounds. We would like to offer you a Data Analytics Internship, 6 months, hybrid, at our Pune office. Stipend Rs 18,000/month, paid on the last working day. Joining formalities: bring original ID proof on day one. For questions, write to [EMAIL].","genuine","email","en","","easy",""),
("Offer Letter\nRole: Marketing Intern\nCompany: [COMPANY] Pvt Ltd (CIN: [REDACTED])\nStart date: [DATE]\nStipend: Rs 10,000 per month\nWorking hours: 10:00 to 18:00, Monday to Friday\nThis internship is unpaid for the first two weeks of training period as per policy and you are not required to pay any fee.","genuine","pdf","en","","medium","Mentions unpaid period; not a fee"),
("Hi [NAME], this is [NAME] from the talent team at [COMPANY]. Your interview is confirmed for [DATE] at 11 AM on Microsoft Teams. The invite has been sent to your college email. There is no fee for any stage of our hiring process.","genuine","email","en","","easy",""),
("Dear [NAME], Congratulations! Based on your performance in the on-campus placement drive, [COMPANY] is pleased to offer you a Pre-Placement Internship starting [DATE]. Details will be shared with your Training and Placement Cell. Kindly confirm acceptance via the placement portal.","genuine","email","en","","easy","Routes through college TPO"),
("Hello [NAME], thanks for applying for the Research Intern position. We are offering a 3-month remote role at Rs 8,000/month. Tasks: literature review and data cleaning, reporting to [NAME] weekly. Contract attached; please read it and reply with questions. Reply from [EMAIL].","genuine","email","en","","medium","Remote and low stipend, still genuine"),
("Sub: Internship confirmation. We confirm your selection for the Summer Internship Programme at [COMPANY] Labs. Please complete the HR onboarding form on our official portal [LINK] using your registered email. Laptop will be provided on day one and returned at the end of the internship.","genuine","email","en","","medium","Laptop provided without deposit; link benign"),
("[COMPANY] Intern Offer: Product Design. Duration: 12 weeks. Stipend INR 22,000/month. Location: [CITY]. Reply 'Accept' to this email to confirm. Offer valid until [DATE] (7 days). Please let us know if you need more time.","genuine","email","en","","medium","Has a deadline, but reasonable"),
("Hi [NAME], following up on our call yesterday. We can offer you the Backend Intern role. Stipend Rs 30,000. I have emailed the formal letter from [EMAIL]. Feel free to verify with our HR on the number listed on our website before signing.","genuine","whatsapp","en","","hard","WhatsApp follow-up of a real process; invites verification"),
("Dear Student, we are glad to offer you a Summer Research Fellowship. This is an unpaid but credit-bearing programme under [UNIVERSITY]. No fee is charged. Letter of intent attached; supervisor: Prof. [NAME].","genuine","email","en","","medium","Unpaid but genuine"),
("Aapko hamari company [COMPANY] me Operations Intern ke roop me select kiya gaya hai. Joining date [DATE], location Gurugram. Stipend Rs 12,000. Aapko koi bhi fees nahi deni hai. Offer letter aapke email par bheja gaya hai.","genuine","whatsapp","hinglish","","medium","Hinglish genuine; counterpart to OL005"),
("Offer of Internship\nWe are pleased to offer you an internship in the Finance team. Your internship will be for 2 months starting [DATE]. You will receive a certificate of completion subject to successful completion. The certificate is issued free of charge.","genuine","pdf","en","","medium","Mentions certificate without fee"),
("Dear [NAME], welcome to [COMPANY]! Your first-day schedule: 9:30 orientation at Reception, 11:00 meet your mentor, 14:00 IT setup. Please carry a government ID and your college ID. Contact [EMAIL] for any queries.","genuine","email","en","","easy","Post-offer onboarding"),
("We are happy to extend an internship offer for the role of UI/UX Intern. Stipend: Rs 15,000/month. Duration: 3 months. This offer is conditional on a standard background verification which is conducted by the company at its own cost. Please sign and return by [DATE].","genuine","email","en","","hard","Mentions verification but company bears cost"),
("Hi [NAME], offer for the Machine Learning Intern role is attached (PDF). Stipend Rs 35,000/month, 6 months, Bangalore office. Joining bonus: none. Interns work on one of three teams chosen after week 2. Let me know if you'd like to talk to a current intern.","genuine","email","en","","medium","High stipend but plausible for ML at product company"),
("Congratulations [NAME]. You are selected for the Government Summer Internship Programme at [DEPT]. Allotment letter attached; report to the Nodal Officer at [OFFICE] on [DATE]. No fee is charged under this programme.","genuine","email","en","","medium","Government internship, synthetic"),
("Dear [NAME], thank you for your interest. Unfortunately we cannot extend an offer at this time, but we will keep your resume on file for 6 months.","genuine","email","en","","easy","Rejection; not scam"),
("Role: Content Intern (Remote)\nStipend: Rs 6,000/month\nHours: 15 per week\nTools: Google Docs, Notion (free accounts)\nPlease sign the NDA attached and send a scan. We will send a calendar invite for kickoff.","genuine","email","en","","medium",""),
("Internship offer: Civil Engineering Trainee at [COMPANY] Constructions. Site: [CITY]. Stipend Rs 9,000 + safety gear provided by the company. Please collect your offer letter from our site office with your college bonafide certificate.","genuine","sms","en","","medium",""),
("Dear [NAME], the Spring Internship Programme at [COMPANY] is open. Apply on our careers page [LINK] only. We never ask for money, bank details or OTPs. Beware of fake messages using our name.","genuine","email","en","","hard","Genuine warning notice that contains scam keywords"),
("Subject: Offer - Student Intern, Mechanical Design\nStipend as per company norms, Rs 14,000. 4 months. Mentor: [NAME]. Kindly confirm via official email. For fee-related questions: there are none.","genuine","email","en","","medium",""),
("Hi [NAME], your internship starts Monday. As discussed, your stipend of Rs 20,000 will be credited to the bank account you share on our HR system after joining, at the end of each month. HR will never ask for your OTP or card details.","genuine","email","en","","hard","Mentions bank account but via HR system, no OTP"),
("Offer letter for [NAME]: Associate Intern, Customer Success, [COMPANY]. Compensation Rs 16,000. The company will reimburse travel up to Rs 2,000 against bills. Please reply to confirm acceptance by [DATE].","genuine","email","en","","medium","Reimbursement flows to intern"),
("Thanks for your interest in [BIG_BRAND_NAME]. All our openings are listed on our official careers site. Recruiters contact only from official company email. Your application is under review; expect an update within 2 weeks.","genuine","email","en","","easy","Application acknowledgement"),
("Hello [NAME], this is a reminder that your internship offer at [COMPANY] expires on [DATE]. If you have accepted another offer, kindly let us know so we can release your seat.","genuine","email","en","","medium","Deadline reminder, polite"),
# ---------------- UNCLEAR (excluded from evaluation) ----------------
("Hi [NAME], we are a startup looking for interns. 5,000 a month, work from home. Send your resume to [EMAIL] (gmail). We will contact you if shortlisted.","scam","email","en","VAGUE|EMAIL","hard","UNCLEAR: could be small genuine startup; excluded until verified"),
("Dear [NAME], you are selected as intern. Stipend Rs 10,000. Please report to the office on [DATE]. Bring Rs 500 for ID card printing, which will be adjusted in your stipend.","scam","sms","en","FEE","hard","UNCLEAR: small fee later adjusted; policy says any pre-joining payment = scam but verify source"),
("Hello [NAME]. Internship opportunity at an MNC, WhatsApp us for JD. Interview Saturday.","genuine","whatsapp","en","VAGUE|CHAN","hard","UNCLEAR: too little information to label"),
("Congratulations [NAME], you are shortlisted. Please attend a paid 5-day training (Rs 3,000, 100% refund and job guarantee after assessment) at our centre.","scam","email","en","FEE","hard","UNCLEAR: training-then-job model; guide section 4.3"),
]

UNCLEAR_PREFIXES = ("UNCLEAR",)

def main():
    out = pathlib.Path(__file__).resolve().parent.parent / "data" / "labeled_starter.csv"
    n_s = n_g = 0
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(COLS)
        for i, (text, label, ch, lang, flags, diff, notes) in enumerate(ROWS, 1):
            unclear = notes.startswith(UNCLEAR_PREFIXES)
            if unclear:
                label = "unclear"
            n_s += label == "scam"; n_g += label == "genuine"
            w.writerow([f"OL{i:03d}", text, label, "synthetic", "hand-written by Claude, see guide s.7",
                        ch, lang, flags, diff, "exclude" if unclear else "unassigned",
                        "yes", "", notes])
    print(f"{len(ROWS)} rows: {n_s} scam, {n_g} genuine, {len(ROWS)-n_s-n_g} unclear -> {out}")

if __name__ == "__main__":
    main()
