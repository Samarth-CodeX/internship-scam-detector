from fastapi.testclient import TestClient
from app.main import app

c = TestClient(app)

SCAM = "Congratulations! You are selected. Pay Rs. 999 registration fee. Contact us on WhatsApp, hr.team@gmail.com. Urgent, reply within 24 hours."
GOOD = "We are pleased to offer you a summer internship at Acme Pvt Ltd after your interview on 3 May. Please see the attached schedule."


def test_scam_is_high():
    d = c.post("/api/analyze", json={"text": SCAM}).json()
    assert d["band"] == "High" and d["red_flags"]


def test_clean_is_low():
    d = c.post("/api/analyze", json={"text": GOOD}).json()
    assert d["band"] == "Low"


def test_validation():
    assert c.post("/api/analyze", json={"text": "hi"}).status_code == 422


def test_index():
    assert "OfferLens" in c.get("/").text
