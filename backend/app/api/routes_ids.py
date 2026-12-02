from fastapi import APIRouter
from app.schemas.models import LogAnalysisRequest, LogAnalysisResponse
from app.models.ids_analyzer import ids_analyzer

router = APIRouter(prefix="/ids", tags=["AI Log & Network Anomaly Detection"])

@router.post("/analyze", response_model=LogAnalysisResponse)
def analyze_logs(payload: LogAnalysisRequest):
    result = ids_analyzer.analyze_logs(payload.logs)
    return result
