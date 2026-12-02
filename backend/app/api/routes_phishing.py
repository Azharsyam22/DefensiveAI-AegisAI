from fastapi import APIRouter
from app.schemas.models import PhishingCheckRequest, PhishingCheckResponse
from app.models.phishing_detector import phishing_detector

router = APIRouter(prefix="/phishing", tags=["Phishing & Malicious URL Detector"])

@router.post("/analyze", response_model=PhishingCheckResponse)
def analyze_phishing(payload: PhishingCheckRequest):
    result = phishing_detector.analyze(
        url=payload.url,
        text=payload.text,
        sender=payload.sender,
        subject=payload.subject
    )
    return result
