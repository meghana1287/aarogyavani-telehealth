"""
Tests for the dataset retrieval layer.

Covers:
    - Dataset loading and validation
    - Symptom normalization (English, Telugu, Hindi, natural language)
    - Retrieval for specific queries (fever, headache, swelling in joints, rashes on hands)
    - get_supporting_symptoms()
    - get_dataset_statistics()
    - Edge cases (empty input, gibberish, multiple symptoms)
"""

import sys
import os
import pytest

# Ensure the backend package is importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "backend"))

from app.services.symptom_normalizer import normalize_symptoms, CANONICAL_SYMPTOMS
from app.services.knowledge_base import MedicalKnowledgeBase, get_knowledge_base
from app.services.retrieval_engine import (
    retrieve_relevant_conditions,
    get_supporting_symptoms,
    get_dataset_statistics,
)


# ═══════════════════════════════════════════════════════════════════════
# Fixture: shared knowledge base instance (loaded once per test session)
# ═══════════════════════════════════════════════════════════════════════

@pytest.fixture(scope="session")
def kb():
    """Load the knowledge base once for all tests."""
    return get_knowledge_base()


# ═══════════════════════════════════════════════════════════════════════
# 1. Dataset loading & validation
# ═══════════════════════════════════════════════════════════════════════

class TestDatasetLoading:
    def test_knowledge_base_loads(self, kb):
        assert kb.is_loaded

    def test_total_records(self, kb):
        assert kb.total_records == 25_000

    def test_disease_count(self, kb):
        assert len(kb.all_diseases) == 30

    def test_symptom_count(self, kb):
        assert len(kb.all_symptoms) == 28

    def test_no_empty_diseases(self, kb):
        for d in kb.all_diseases:
            assert d.strip() != ""

    def test_no_empty_symptoms(self, kb):
        for s in kb.all_symptoms:
            assert s.strip() != ""

    def test_every_disease_has_records(self, kb):
        for d, profile in kb.disease_profiles.items():
            assert profile["total_records"] > 0, f"{d} has 0 records"

    def test_every_disease_has_symptoms(self, kb):
        for d, profile in kb.disease_profiles.items():
            assert len(profile["symptom_set"]) > 0, f"{d} has 0 symptoms"

    def test_disease_names_preserved(self, kb):
        """Disease names must be exactly as in CSV — no lowering, no renaming."""
        expected = {
            "Allergy", "Anemia", "Anxiety", "Arthritis", "Asthma",
            "Bronchitis", "COVID-19", "Chronic Kidney Disease",
            "Common Cold", "Dementia", "Depression", "Dermatitis",
            "Diabetes", "Epilepsy", "Food Poisoning", "Gastritis",
            "Heart Disease", "Hypertension", "IBS", "Influenza",
            "Liver Disease", "Migraine", "Obesity", "Parkinson's",
            "Pneumonia", "Sinusitis", "Stroke", "Thyroid Disorder",
            "Tuberculosis", "Ulcer",
        }
        assert kb.all_diseases == expected


# ═══════════════════════════════════════════════════════════════════════
# 2. Symptom normalization
# ═══════════════════════════════════════════════════════════════════════

class TestSymptomNormalization:
    """All outputs must be canonical symptoms from the Healthcare CSV."""

    def test_single_symptom(self):
        assert normalize_symptoms("fever") == ["fever"]

    def test_two_symptoms_with_and(self):
        result = normalize_symptoms("fever and cough")
        assert "fever" in result
        assert "cough" in result

    def test_comma_separated(self):
        result = normalize_symptoms("fever, headache, cough")
        assert set(result) == {"fever", "headache", "cough"}

    def test_swelling_in_joints(self):
        result = normalize_symptoms("swelling in joints")
        assert "swelling" in result or "joint pain" in result
        # Both should ideally be detected
        assert "joint pain" in result, "Should detect 'joint pain' from 'joints'"

    def test_rashes_on_hands(self):
        result = normalize_symptoms("rashes on hands")
        assert "rash" in result

    def test_plural_form(self):
        assert "rash" in normalize_symptoms("rashes")

    def test_colloquial(self):
        assert "headache" in normalize_symptoms("my head is aching")

    def test_body_ache(self):
        assert "muscle pain" in normalize_symptoms("body ache")

    def test_stomach_ache(self):
        assert "abdominal pain" in normalize_symptoms("stomach ache")

    def test_breathlessness(self):
        assert "shortness of breath" in normalize_symptoms("breathlessness")

    def test_loose_motions(self):
        assert "diarrhea" in normalize_symptoms("loose motions")

    def test_hindi_fever(self):
        assert "fever" in normalize_symptoms("बुखार")

    def test_telugu_headache(self):
        assert "headache" in normalize_symptoms("తలనొప్పి")

    def test_empty_string(self):
        assert normalize_symptoms("") == []

    def test_whitespace_only(self):
        assert normalize_symptoms("   ") == []

    def test_gibberish(self):
        assert normalize_symptoms("xyzzy foobar") == []

    def test_no_invented_symptoms(self):
        """normalize_symptoms must only return known canonical symptoms."""
        all_valid = set(CANONICAL_SYMPTOMS)
        for text in ["fever", "headache and rash", "body ache", "loose motions"]:
            for sym in normalize_symptoms(text):
                assert sym in all_valid, f"Invented symptom: {sym}"

    def test_mixed_language(self):
        result = normalize_symptoms("fever and तलनొప్పి")
        assert "fever" in result


# ═══════════════════════════════════════════════════════════════════════
# 3. Retrieval: specific queries
# ═══════════════════════════════════════════════════════════════════════

class TestRetrieval:
    """Test the four examples specified in the task."""

    def test_fever_returns_results(self):
        results = retrieve_relevant_conditions("fever", top_n=5)
        assert len(results) > 0
        assert all(r["score"] > 0 for r in results)

    def test_fever_all_diseases_from_dataset(self, kb):
        results = retrieve_relevant_conditions("fever", top_n=30)
        for r in results:
            assert r["disease"] in kb.all_diseases, \
                f"Invented disease: {r['disease']}"

    def test_fever_has_matched_symptoms(self):
        results = retrieve_relevant_conditions("fever", top_n=1)
        assert "fever" in results[0]["matched_symptoms"]

    def test_headache_returns_results(self):
        results = retrieve_relevant_conditions("headache", top_n=5)
        assert len(results) > 0
        for r in results:
            assert "headache" in r["matched_symptoms"]

    def test_swelling_in_joints(self):
        results = retrieve_relevant_conditions("swelling in joints", top_n=5)
        assert len(results) > 0
        # At least one result should match swelling or joint pain
        all_matched = set()
        for r in results:
            all_matched.update(r["matched_symptoms"])
        assert ("swelling" in all_matched) or ("joint pain" in all_matched)

    def test_rashes_on_hands(self):
        results = retrieve_relevant_conditions("rashes on hands", top_n=5)
        assert len(results) > 0
        assert "rash" in results[0]["matched_symptoms"]

    def test_multi_symptom_uses_cooccurrence(self):
        results = retrieve_relevant_conditions(["fever", "cough"], top_n=5)
        assert len(results) > 0
        for r in results:
            assert r["co_occurrence_count"] >= 0
            assert r["co_occurrence_rate"] >= 0

    def test_results_are_sorted_by_score(self):
        results = retrieve_relevant_conditions("fever", top_n=10)
        scores = [r["score"] for r in results]
        assert scores == sorted(scores, reverse=True)

    def test_no_results_for_empty(self):
        assert retrieve_relevant_conditions("") == []

    def test_no_results_for_gibberish(self):
        assert retrieve_relevant_conditions("xyzzy foobar") == []

    def test_accepts_pre_normalized_list(self):
        results = retrieve_relevant_conditions(["fever", "headache"], top_n=3)
        assert len(results) > 0

    def test_result_structure(self):
        results = retrieve_relevant_conditions("fever", top_n=1)
        r = results[0]
        required_keys = {
            "disease", "score", "matched_symptoms", "unmatched_symptoms",
            "co_occurrence_count", "co_occurrence_rate",
            "any_match_count", "total_records", "supporting_frequencies",
        }
        assert required_keys.issubset(r.keys())


# ═══════════════════════════════════════════════════════════════════════
# 4. get_supporting_symptoms
# ═══════════════════════════════════════════════════════════════════════

class TestSupportingSymptoms:
    def test_known_disease(self):
        result = get_supporting_symptoms("Diabetes")
        assert result is not None
        assert result["disease"] == "Diabetes"
        assert result["total_records"] > 0
        assert result["symptom_count"] > 0
        assert len(result["symptoms"]) > 0

    def test_symptom_entry_structure(self):
        result = get_supporting_symptoms("Allergy")
        sym = result["symptoms"][0]
        assert "name" in sym
        assert "count" in sym
        assert "frequency" in sym
        assert 0 < sym["frequency"] <= 1.0

    def test_sorted_by_frequency(self):
        result = get_supporting_symptoms("Migraine")
        freqs = [s["frequency"] for s in result["symptoms"]]
        assert freqs == sorted(freqs, reverse=True)

    def test_unknown_disease(self):
        assert get_supporting_symptoms("Imaginary Disease") is None

    def test_all_diseases_queryable(self, kb):
        for disease in kb.all_diseases:
            result = get_supporting_symptoms(disease)
            assert result is not None, f"Could not get profile for {disease}"


# ═══════════════════════════════════════════════════════════════════════
# 5. get_dataset_statistics
# ═══════════════════════════════════════════════════════════════════════

class TestDatasetStatistics:
    def test_returns_dict(self):
        stats = get_dataset_statistics()
        assert isinstance(stats, dict)

    def test_total_records(self):
        stats = get_dataset_statistics()
        assert stats["total_records"] == 25_000

    def test_total_diseases(self):
        stats = get_dataset_statistics()
        assert stats["total_diseases"] == 30

    def test_total_symptoms(self):
        stats = get_dataset_statistics()
        assert stats["total_symptoms"] == 28

    def test_diseases_list(self):
        stats = get_dataset_statistics()
        assert "Diabetes" in stats["diseases"]
        assert "Parkinson's" in stats["diseases"]

    def test_symptoms_list(self):
        stats = get_dataset_statistics()
        assert "fever" in stats["symptoms"]
        assert "headache" in stats["symptoms"]

    def test_records_per_disease(self):
        stats = get_dataset_statistics()
        for d, count in stats["records_per_disease"].items():
            assert count > 0
        assert sum(stats["records_per_disease"].values()) == 25_000


# ═══════════════════════════════════════════════════════════════════════
# 6. Integration: end-to-end text → ranked diseases
# ═══════════════════════════════════════════════════════════════════════

class TestEndToEnd:
    def test_natural_language_fever(self):
        """'I have a fever' should return disease candidates."""
        results = retrieve_relevant_conditions("I have a fever", top_n=3)
        assert len(results) >= 1
        assert "fever" in results[0]["matched_symptoms"]

    def test_multi_symptom_sentence(self):
        """'I have fever and headache and cough' should match all three."""
        results = retrieve_relevant_conditions(
            "I have fever and headache and cough", top_n=3
        )
        assert len(results) >= 1
        all_matched = set()
        for r in results:
            all_matched.update(r["matched_symptoms"])
        assert {"fever", "headache", "cough"}.issubset(all_matched)

    def test_hindi_input(self):
        results = retrieve_relevant_conditions("बुखार और सिरदर्द", top_n=3)
        assert len(results) >= 1

    def test_descriptive_input(self):
        """'my joints are swollen and I feel dizzy' → joint pain + swelling + dizziness."""
        results = retrieve_relevant_conditions(
            "my joints are swollen and I feel dizzy", top_n=3
        )
        assert len(results) >= 1
