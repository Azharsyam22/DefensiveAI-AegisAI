from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from app.core.learning_store import active_learning_store

router = APIRouter(prefix="/learning", tags=["Active Continuous Learning Engine"])

class LearningFeedbackRequest(BaseModel):
    module: str = Field(..., description="Module identifier: 'phishing' or 'promptguard'")
    input_text: str = Field(..., description="Input URL, text, or prompt being labeled")
    is_malicious: bool = Field(..., description="True if malicious/phishing, False if benign/safe")
    user_notes: Optional[str] = Field("", description="Optional justification or context from user")

@router.post("/feedback")
def submit_feedback(payload: LearningFeedbackRequest):
    if payload.module not in ["phishing", "promptguard"]:
        raise HTTPException(status_code=400, detail="Modul harus 'phishing' atau 'promptguard'")
    if not payload.input_text.strip():
        raise HTTPException(status_code=400, detail="Input teks tidak boleh kosong")

    result = active_learning_store.record_feedback(
        module=payload.module,
        input_text=payload.input_text,
        is_phishing_or_malicious=payload.is_malicious,
        user_notes=payload.user_notes
    )
    return result

@router.get("/stats")
def get_learning_stats():
    return active_learning_store.get_stats()

@router.get("/history")
def get_learning_history():
    store = active_learning_store.load_store()
    return {
        "metadata": store.get("metadata", {}),
        "recent_phishing_feedback": store.get("phishing_feedback", [])[-10:],
        "recent_prompt_feedback": store.get("prompt_feedback", [])[-10:]
    }
