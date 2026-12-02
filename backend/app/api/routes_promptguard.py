from fastapi import APIRouter
from app.schemas.models import PromptGuardRequest, PromptGuardResponse
from app.models.prompt_guard import prompt_guard

router = APIRouter(prefix="/prompt-guard", tags=["LLM Prompt Injection Firewall"])

@router.post("/evaluate", response_model=PromptGuardResponse)
def evaluate_prompt(payload: PromptGuardRequest):
    result = prompt_guard.evaluate(
        prompt=payload.prompt,
        context=payload.context,
        strictness=payload.strictness
    )
    return result
