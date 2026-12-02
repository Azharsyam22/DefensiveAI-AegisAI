from fastapi import APIRouter
from app.schemas.models import EvaluationDashboardResponse
from app.evaluation.metrics_engine import metrics_engine

router = APIRouter(prefix="/evaluation", tags=["Model Evaluation & Error Analysis"])

@router.get("/metrics", response_model=EvaluationDashboardResponse)
def get_metrics():
    return metrics_engine.get_evaluation_data()
