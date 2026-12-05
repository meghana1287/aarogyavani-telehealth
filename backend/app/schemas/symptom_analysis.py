"""
Pydantic schemas for the Gemini-grounded symptom analysis pipeline.

These schemas define the structured response from the GeminiReasoner
and are independent of the existing SymptomRequest/SymptomResponse
in routers/symptoms.py (which remain unchanged).
"""

from typing import List, Optional
from pydantic import BaseModel, Field


class ConditionAnalysis(BaseModel):
    """A single candidate condition returned by the Gemini reasoning layer."""

    condition: str = Field(
        ...,
        description="Disease name — exactly as it appears in the dataset when sourced from dataset",
    )
    why_it_may_be_related: str = Field(
        ...,
        description="Clinical reasoning connecting the patient's symptoms to this condition",
    )
    supporting_symptoms: List[str] = Field(
        default_factory=list,
        description="Which of the patient's symptoms support this condition",
    )
    missing_information: List[str] = Field(
        default_factory=list,
        description="Additional symptoms or history that would strengthen/weaken this hypothesis",
    )
    recommended_specialist: str = Field(
        default="",
        description="Medical specialist most appropriate for this condition",
    )
    specialist_reason: str = Field(
        default="",
        description="Clinical reason why this specialist is recommended for the condition",
    )
    urgency: str = Field(
        default="routine",
        description="'routine', 'urgent', or 'emergency'",
    )


class GeminiAnalysisResponse(BaseModel):
    """Full structured response from the Gemini reasoning service."""

    conditions: List[ConditionAnalysis] = Field(
        default_factory=list,
        description="Up to 3 candidate conditions, ordered by plausibility",
    )
    follow_up_questions: List[str] = Field(
        default_factory=list,
        description="Questions to ask the patient for better differentiation",
    )
    needs_more_information: bool = Field(
        default=False,
        description="True when the symptom evidence is insufficient for confident analysis",
    )
    guidance: str = Field(
        default="",
        description="Practical precautions and next steps for the patient",
    )
    precautions: List[str] = Field(
        default_factory=list,
        description="Preliminary precautions and home-care steps the patient should take right now",
    )
    sources: List[str] = Field(
        default_factory=list,
        description="Grounding and medical reference sources used in analysis",
    )
    disclaimer: str = Field(
        default="This is a preliminary AI-assisted analysis and is not a confirmed diagnosis. "
        "Please consult a qualified medical professional for proper evaluation and treatment.",
    )


class AnalysisInput(BaseModel):
    """Input bundle passed to the Gemini reasoning service."""

    original_text: str
    detected_symptoms: List[str]
    candidates: List[dict]          # from retrieval_engine.retrieve_relevant_conditions
    supporting_data: dict           # from retrieval_engine.get_dataset_statistics (summary)
    language: str = "eng"
