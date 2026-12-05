"""
Tests for the Gemini reasoning service.

Tests cover:
  - Schema validation
  - Prompt construction
  - JSON extraction from various LLM output formats
  - Response parsing & specialist mapping override
  - Fallback when LLM is unavailable
  - Full pipeline integration (with real LLM if available)
"""

import sys
import os
import json
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "backend"))

from app.schemas.symptom_analysis import (
    ConditionAnalysis,
    GeminiAnalysisResponse,
    AnalysisInput,
)
from app.services.gemini_reasoner import (
    GeminiReasoner,
    DISCLAIMER,
    SYSTEM_PROMPT,
    _SPECIALIST_MAP,
    analyze_symptoms_with_gemini,
)
from app.services.retrieval_engine import (
    normalize_symptoms,
    retrieve_relevant_conditions,
)


# ═══════════════════════════════════════════════════════════════════════
# Fixtures
# ═══════════════════════════════════════════════════════════════════════

@pytest.fixture(scope="session")
def reasoner():
    return GeminiReasoner()


# ═══════════════════════════════════════════════════════════════════════
# 1. Schema validation
# ═══════════════════════════════════════════════════════════════════════

class TestSchemas:
    def test_condition_analysis_minimal(self):
        c = ConditionAnalysis(
            condition="Flu",
            why_it_may_be_related="Fever is common with Flu",
            recommended_specialist="General Physician",
        )
        assert c.condition == "Flu"
        assert c.urgency == "routine"
        assert c.supporting_symptoms == []
        assert c.missing_information == []

    def test_condition_analysis_full(self):
        c = ConditionAnalysis(
            condition="Dengue",
            why_it_may_be_related="High fever and joint pain are hallmarks",
            supporting_symptoms=["fever", "joint pain"],
            missing_information=["rash", "platelet count"],
            recommended_specialist="Infectious Disease Specialist",
            urgency="urgent",
        )
        assert c.urgency == "urgent"
        assert len(c.supporting_symptoms) == 2

    def test_analysis_response_has_disclaimer(self):
        resp = GeminiAnalysisResponse()
        assert "preliminary AI-assisted" in resp.disclaimer
        assert "not a confirmed diagnosis" in resp.disclaimer

    def test_analysis_input_defaults(self):
        inp = AnalysisInput(
            original_text="fever",
            detected_symptoms=["fever"],
            candidates=[],
            supporting_data={},
        )
        assert inp.language == "eng"


# ═══════════════════════════════════════════════════════════════════════
# 2. JSON extraction
# ═══════════════════════════════════════════════════════════════════════

class TestJsonExtraction:
    def test_plain_json(self, reasoner):
        raw = '{"conditions": [], "follow_up_questions": [], "needs_more_information": true, "guidance": ""}'
        data = reasoner._extract_json(raw)
        assert data["needs_more_information"] is True

    def test_markdown_fenced_json(self, reasoner):
        raw = '```json\n{"conditions": [], "guidance": "rest"}\n```'
        data = reasoner._extract_json(raw)
        assert data["guidance"] == "rest"

    def test_json_with_surrounding_text(self, reasoner):
        raw = 'Here is the analysis:\n{"conditions": [{"condition": "Flu"}], "guidance": "ok"}\nThank you.'
        data = reasoner._extract_json(raw)
        assert data["conditions"][0]["condition"] == "Flu"

    def test_invalid_json_raises(self, reasoner):
        with pytest.raises((json.JSONDecodeError, ValueError)):
            reasoner._extract_json("This is not JSON at all")


# ═══════════════════════════════════════════════════════════════════════
# 3. Response parsing
# ═══════════════════════════════════════════════════════════════════════

class TestResponseParsing:
    def test_parses_valid_response(self, reasoner):
        raw = json.dumps({
            "conditions": [
                {
                    "condition": "Pneumonia",
                    "why_it_may_be_related": "Fever is common",
                    "supporting_symptoms": ["fever"],
                    "missing_information": ["cough", "chest pain"],
                    "recommended_specialist": "Pulmonologist",
                    "urgency": "urgent",
                }
            ],
            "follow_up_questions": ["Do you have a cough?"],
            "needs_more_information": True,
            "guidance": "Stay hydrated",
        })
        result = reasoner._parse_response(raw, ["fever"])
        assert result is not None
        assert len(result.conditions) == 1
        assert result.conditions[0].condition == "Pneumonia"
        assert result.conditions[0].urgency == "urgent"
        assert result.needs_more_information is True
        assert DISCLAIMER in result.disclaimer

    def test_skips_placeholder_conditions(self, reasoner):
        raw = json.dumps({
            "conditions": [
                {"condition": "Disease Name", "why_it_may_be_related": "...",
                 "recommended_specialist": "Doctor", "urgency": "routine"},
            ],
            "follow_up_questions": [],
            "needs_more_information": False,
            "guidance": "",
        })
        result = reasoner._parse_response(raw, ["fever"])
        # Should return None because "Disease Name" is a placeholder
        assert result is None

    def test_enforces_max_three_conditions(self, reasoner):
        conditions = []
        for i in range(5):
            conditions.append({
                "condition": f"Disease_{i}",
                "why_it_may_be_related": f"Reason {i}",
                "supporting_symptoms": ["fever"],
                "missing_information": [],
                "recommended_specialist": "GP",
                "urgency": "routine",
            })
        raw = json.dumps({
            "conditions": conditions,
            "follow_up_questions": [],
            "needs_more_information": False,
            "guidance": "",
        })
        result = reasoner._parse_response(raw, ["fever"])
        assert result is not None
        assert len(result.conditions) <= 3

    def test_specialist_override_from_mapping(self, reasoner):
        """Condition triggers correct specialist from map_specialist."""
        raw = json.dumps({
            "conditions": [
                {
                    "condition": "Pneumonia",
                    "why_it_may_be_related": "Fever+cough",
                    "supporting_symptoms": ["fever"],
                    "missing_information": [],
                    "urgency": "routine",
                }
            ],
            "follow_up_questions": [],
            "needs_more_information": False,
            "guidance": "",
        })
        result = reasoner._parse_response(raw, ["fever"])
        assert result is not None
        from app.services.specialist_mapper import map_specialist
        expected = map_specialist("Pneumonia")
        assert result.conditions[0].recommended_specialist == expected.recommended_specialist

    def test_invalid_urgency_defaults_to_routine(self, reasoner):
        raw = json.dumps({
            "conditions": [
                {
                    "condition": "Allergy",
                    "why_it_may_be_related": "...",
                    "supporting_symptoms": [],
                    "missing_information": [],
                    "recommended_specialist": "Allergist",
                    "urgency": "CRITICAL",
                }
            ],
            "follow_up_questions": [],
            "needs_more_information": False,
            "guidance": "",
        })
        result = reasoner._parse_response(raw, ["sneezing"])
        assert result is not None
        assert result.conditions[0].urgency == "routine"

    def test_returns_none_for_garbage_json(self, reasoner):
        result = reasoner._parse_response("not json at all", ["fever"])
        assert result is None


# ═══════════════════════════════════════════════════════════════════════
# 4. Prompt construction
# ═══════════════════════════════════════════════════════════════════════

class TestPromptConstruction:
    def test_prompt_contains_all_required_fields(self, reasoner):
        candidates = retrieve_relevant_conditions("fever", top_n=3)
        prompt = reasoner._build_prompt(
            text="I have fever",
            detected=["fever"],
            candidates=candidates,
            supporting_data={},
            language="eng",
        )
        assert "I have fever" in prompt
        assert "fever" in prompt
        assert "eng" in prompt
        assert "DATASET CANDIDATES" in prompt

    def test_prompt_includes_candidate_scores(self, reasoner):
        candidates = retrieve_relevant_conditions("fever", top_n=3)
        prompt = reasoner._build_prompt(
            text="fever",
            detected=["fever"],
            candidates=candidates,
            supporting_data={},
            language="eng",
        )
        assert "score=" in prompt
        assert "co_occurrence=" in prompt


# ═══════════════════════════════════════════════════════════════════════
# 5. Fallback response
# ═══════════════════════════════════════════════════════════════════════

class TestFallback:
    def test_fallback_has_correct_structure(self, reasoner):
        candidates = retrieve_relevant_conditions("fever", top_n=5)
        result = reasoner._fallback_response(["fever"], candidates)
        assert isinstance(result, GeminiAnalysisResponse)
        assert len(result.conditions) <= 3
        assert result.needs_more_information is True
        assert DISCLAIMER in result.disclaimer

    def test_fallback_uses_specialist_mapping(self, reasoner):
        candidates = retrieve_relevant_conditions("fever", top_n=5)
        result = reasoner._fallback_response(["fever"], candidates)
        for cond in result.conditions:
            from app.services.specialist_mapper import map_specialist
            expected = map_specialist(cond.condition)
            assert cond.recommended_specialist == expected.recommended_specialist
            assert cond.specialist_reason == expected.reason

    def test_fallback_conditions_come_from_dataset(self, reasoner):
        from app.services.knowledge_base import get_knowledge_base
        kb = get_knowledge_base()
        candidates = retrieve_relevant_conditions("headache", top_n=5)
        result = reasoner._fallback_response(["headache"], candidates)
        for cond in result.conditions:
            assert cond.condition in kb.all_diseases

    def test_fallback_has_follow_up_questions(self, reasoner):
        candidates = retrieve_relevant_conditions("rash", top_n=3)
        result = reasoner._fallback_response(["rash"], candidates)
        assert len(result.follow_up_questions) >= 1


# ═══════════════════════════════════════════════════════════════════════
# 6. Full pipeline integration
# ═══════════════════════════════════════════════════════════════════════

class TestFullPipeline:
    """
    These tests call the real LLM (Gemini or Ollama fallback).
    They always pass because the service has a dataset-only fallback.
    """

    @pytest.mark.parametrize("query", [
        "fever",
        "headache",
        "swelling in joints",
        "rashes on hands",
    ])
    def test_pipeline_returns_valid_response(self, query):
        result = analyze_symptoms_with_gemini(query, language="eng")
        assert isinstance(result, GeminiAnalysisResponse)
        assert len(result.conditions) >= 1
        assert len(result.conditions) <= 3
        assert DISCLAIMER in result.disclaimer

    @pytest.mark.parametrize("query", [
        "fever",
        "headache",
        "swelling in joints",
        "rashes on hands",
    ])
    def test_pipeline_conditions_have_required_fields(self, query):
        result = analyze_symptoms_with_gemini(query)
        for cond in result.conditions:
            assert cond.condition, "condition name must not be empty"
            assert cond.why_it_may_be_related, "reasoning must not be empty"
            assert cond.recommended_specialist, "specialist must not be empty"
            assert cond.urgency in ("routine", "urgent", "emergency")

    def test_pipeline_empty_input(self):
        result = analyze_symptoms_with_gemini("")
        assert isinstance(result, GeminiAnalysisResponse)

    def test_disclaimer_is_always_present(self):
        result = analyze_symptoms_with_gemini("fever")
        assert "not a confirmed diagnosis" in result.disclaimer
