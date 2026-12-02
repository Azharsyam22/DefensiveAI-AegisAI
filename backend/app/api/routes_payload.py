from fastapi import APIRouter
from app.schemas.models import PayloadAnalysisRequest, PayloadAnalysisResponse
from app.models.payload_inspector import payload_inspector

router = APIRouter(prefix="/payload", tags=["Static Script & Malware Payload Analysis"])

@router.post("/analyze", response_model=PayloadAnalysisResponse)
def analyze_payload(payload: PayloadAnalysisRequest):
    result = payload_inspector.analyze(
        script_content=payload.script_content,
        filename=payload.filename or "script.txt",
        script_type=payload.script_type or "auto"
    )
    return result
