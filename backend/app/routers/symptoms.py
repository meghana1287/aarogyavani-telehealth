from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
from app.core.database import get_db
from app.models.user import User
from app.models.symptoms import SymptomAnalysisLog
from app.api.deps import get_current_user

# New Pipeline Services
from app.services.retrieval_engine import normalize_symptoms, retrieve_relevant_conditions
from app.services.gemini_reasoner import analyze_symptoms_with_gemini
from app.services.triage_engine import evaluate_urgency, generate_follow_up_questions

router = APIRouter(prefix="/symptoms", tags=["Symptom Analysis"])

class SymptomRequest(BaseModel):
    text: str = ""
    language: str = "eng"

class ConditionItem(BaseModel):
    condition: str
    reason: str
    supporting_symptoms: List[str]
    recommended_specialist: str
    urgency: str

class SymptomResponse(BaseModel):
    success: bool
    original_input: str
    detected_symptoms: List[str]
    possible_conditions: List[ConditionItem]
    follow_up_questions: List[str]
    red_flags: List[str]
    overall_urgency: str
    precautions: List[str]
    guidance: str
    sources: List[str]
    disclaimer: str

@router.post("/analyze", response_model=SymptomResponse)
def analyze_symptoms(
    payload: SymptomRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    text = payload.text.strip()
    if not text:
        return SymptomResponse(
            success=False,
            original_input="",
            detected_symptoms=[],
            possible_conditions=[],
            follow_up_questions=[],
            red_flags=[],
            overall_urgency="routine",
            precautions=[],
            guidance="",
            sources=[],
            disclaimer="No input provided."
        )

    # 1. Triage / Urgency Layer
    urgency_res = evaluate_urgency(text)
    overall_urgency = urgency_res["urgency"]
    red_flags = []
    if overall_urgency in ("emergency", "urgent"):
        red_flags.append(urgency_res["reason"])

    # 2. Symptom Normalization
    detected = normalize_symptoms(text)

    # 3. Healthcare Dataset Retrieval
    # We call analyze_symptoms_with_gemini, which internally runs retrieval
    gemini_res = analyze_symptoms_with_gemini(text, language=payload.language)

    # 4. Extract possible conditions and specialist mapping
    conditions = []
    if gemini_res and gemini_res.conditions:
        for c in gemini_res.conditions:
            conditions.append(ConditionItem(
                condition=c.condition,
                reason=c.why_it_may_be_related,
                supporting_symptoms=c.supporting_symptoms,
                recommended_specialist=c.recommended_specialist,
                urgency=c.urgency
            ))

    # 4b. Re-evaluate overall urgency based on Gemini predictions
    urgency_scores = {"routine": 0, "needs_medical_review": 1, "urgent": 2, "emergency": 3}
    for c in conditions:
        gemini_urgency = c.urgency.lower()
        if gemini_urgency in urgency_scores and urgency_scores[gemini_urgency] > urgency_scores.get(overall_urgency, 0):
            overall_urgency = gemini_urgency
            if gemini_urgency in ("emergency", "urgent"):
                flag_text = f"AI predicted {gemini_urgency} condition: {c.condition}"
                if flag_text not in red_flags:
                    red_flags.append(flag_text)

    # 5. Follow-up questions (Prefer triage engine for dynamic follow ups based on detected symptoms)
    follow_ups = generate_follow_up_questions(text, detected)

    # Store Audit Log (Best effort based on new schema)
    try:
        log = SymptomAnalysisLog(
            patient_id=current_user.id,
            raw_symptoms=text,
            language_code=payload.language,
            normalized_symptoms=detected,
            predicted_category=conditions[0].condition if conditions else "Unknown",
            confidence_score=0.9, # Placeholder for backward compatibility
            recommended_specialization=conditions[0].recommended_specialist if conditions else "",
            urgency=overall_urgency,
            urgency_reason=urgency_res.get("reason"),
            is_emergency=(overall_urgency == "emergency"),
            needs_clarification=len(conditions) == 0,
            model_version="Pipeline-v2.0"
        )
        db.add(log)
        db.commit()
    except Exception as e:
        db.rollback()

    # Combine detected symptoms with input text context if needed
    display_symptoms = list(detected)
    if not display_symptoms:
        display_symptoms = [text]
    elif text.lower().strip() in ("cold", "colds", "common cold") and "cold" not in display_symptoms:
        display_symptoms.insert(0, "cold")

    sources = gemini_res.sources if (gemini_res and gemini_res.sources) else [
        "Google Search Grounded Medical Research",
        "AarogyaVani Clinical Reference Knowledge Base",
        "Clinical Specialist Mapping"
    ]

    precautions = (gemini_res.precautions if (gemini_res and gemini_res.precautions) else [])
    guidance = (gemini_res.guidance if (gemini_res and gemini_res.guidance) else "")

    return SymptomResponse(
        success=True,
        original_input=text,
        detected_symptoms=display_symptoms,
        possible_conditions=conditions,
        follow_up_questions=follow_ups,
        red_flags=red_flags,
        overall_urgency=overall_urgency,
        precautions=precautions,
        guidance=guidance,
        sources=sources,
        disclaimer="This is a preliminary AI-assisted analysis and is not a confirmed medical diagnosis."
    )

