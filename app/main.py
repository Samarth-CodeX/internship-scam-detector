from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from .scorer import score

STATIC = Path(__file__).parent / "static"
MAX_CHARS = 20000  # guess

app = FastAPI(title="OfferLens", version="0.1.0")


class AnalyzeRequest(BaseModel):
    text: str = Field(..., min_length=20, max_length=MAX_CHARS)


class RedFlag(BaseModel):
    id: str
    message: str
    evidence: str


class AnalyzeResponse(BaseModel):
    score: int
    band: str
    red_flags: list[RedFlag]
    disclaimer: str


DISCLAIMER = ("Placeholder rule-based score. Never a guarantee of safety: "
              "always verify the company through its official website.")


@app.post("/api/analyze", response_model=AnalyzeResponse)
def analyze(req: AnalyzeRequest):
    r = score(req.text)
    return AnalyzeResponse(score=r.score, band=r.band, red_flags=r.red_flags, disclaimer=DISCLAIMER)


@app.get("/")
def index():
    return FileResponse(STATIC / "index.html")
