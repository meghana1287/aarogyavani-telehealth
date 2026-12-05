from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from app.core.database import get_db
from app.models.user import User
from app.api.deps import get_current_user
from app.services.chat_service import ChatService

router = APIRouter(prefix="/chat", tags=["Chatbot"])


class ChatRequest(BaseModel):
    message: str
    language: str


class ConditionItem(BaseModel):
    condition: str
    reason: str
    supporting_symptoms: List[str]
    recommended_specialist: str
    urgency: str


class AnalysisData(BaseModel):
    success: bool
    original_input: str
    detected_symptoms: List[str]
    possible_conditions: List[ConditionItem]
    follow_up_questions: List[str]
    red_flags: List[str]
    overall_urgency: str
    disclaimer: str


class ChatResponse(BaseModel):
    reply: str
    action: str = "none"           # "none" | "analysis_available"
    analysis_data: Optional[AnalysisData] = None


@router.post("/", response_model=ChatResponse)
def chat_with_ai(
    payload: ChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not payload.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")

    chat_service = ChatService()
    result = chat_service.process_message(
        db, current_user.id, payload.message, payload.language
    )

    return ChatResponse(
        reply=result.get("reply", ""),
        action=result.get("action", "none"),
        analysis_data=result.get("analysis_data"),
    )
