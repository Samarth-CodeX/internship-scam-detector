import pytest

from offerlens import score_offer

SCAM = """Congratulations! You are selected for Data Entry Internship.
Stipend: Rs 40,000 per month. Pay Rs 999 registration fee to confirm your seat.
Join our Telegram group only. Reply urgently, offer expires within 24 hours.
HR: careers.techcorp@gmail.com"""

GENUINE = """Dear Asha, following your technical round and HR round interviews, we are
pleased to offer you a Software Internship at Acme Pvt Ltd. Stipend: Rs 15,000 per month.
Please reply to hr@acme.example by 30 June. Acme does not charge any fee at any stage."""


def codes(text):
    return {f.code for f in score_offer(text).flags}


def test_scam_is_high_with_all_flags():
    r = score_offer(SCAM)
    assert r.band == "High"
    assert {"fee_request", "chat_app_contact", "free_mail_sender", "urgency",
            "no_interview", "unrealistic_stipend"} == {f.code for f in r.flags}


def test_genuine_looking_is_low():
    r = score_offer(GENUINE)
    assert r.band == "Low"
    assert r.flags == []


@pytest.mark.parametrize("text", [
    "Please pay ₹500 as security deposit.",
    "A training fee of Rs. 1,500 is payable.",
    "Send the registration fee via UPI today.",
])
def test_fee_variants(text):
    assert "fee_request" in codes(text)


def test_fee_negation_not_flagged():
    assert "fee_request" not in codes("There is no registration fee. Interview on Monday.")


def test_chat_app_and_free_mail():
    assert "chat_app_contact" in codes("Contact us on WhatsApp +91 98xxxxxx")
    assert "free_mail_sender" in codes("Write to hr@yahoo.in")
    assert "free_mail_sender" not in codes("Write to hr@acme.com")


def test_urgency_and_interview():
    assert "urgency" in codes("Join immediately, limited seats!")
    assert "no_interview" in codes("You are selected for the internship.")
    assert "no_interview" not in codes("You are selected after your interview for the internship.")


@pytest.mark.parametrize("text,expected", [
    ("Stipend: 15000 per month", False),
    ("Stipend ₹50,000 per month", True),
    ("Earn 1 lakh per month", True),
    ("Stipend of 50k monthly", True),
    ("Stipend Rs 3 LPA", False),
])
def test_stipend(text, expected):
    assert ("unrealistic_stipend" in codes(text)) is expected


def test_never_safe_and_always_note():
    for text in ["", GENUINE, SCAM]:
        r = score_offer(text)
        assert r.band in {"Low", "Medium", "High"}
        assert "verify" in r.note.lower()
        assert "safe" not in r.band.lower()


def test_empty_input():
    assert score_offer("").band == "Low"
