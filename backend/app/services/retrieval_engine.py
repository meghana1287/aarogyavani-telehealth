"""
Retrieval Engine — query the Medical Knowledge Base with symptoms.

Public API (the four functions specified):
    normalize_symptoms(text)             → List[str]
    retrieve_relevant_conditions(...)    → List[dict]
    get_supporting_symptoms(disease)     → dict
    get_dataset_statistics()             → dict
"""

import logging
from typing import List, Dict, Optional, Union

from app.services.knowledge_base import get_knowledge_base, MedicalKnowledgeBase
from app.services.symptom_normalizer import (
    normalize_symptoms as _normalize,
    CANONICAL_SYMPTOMS,
)

logger = logging.getLogger(__name__)


# ──────────────────────────────────────────────────────────────────────
# 1.  normalize_symptoms
# ──────────────────────────────────────────────────────────────────────

def normalize_symptoms(text: str) -> List[str]:
    """
    Map free-form natural-language text to canonical symptom names.

    >>> normalize_symptoms("fever and cough")
    ['cough', 'fever']
    >>> normalize_symptoms("swelling in joints")
    ['joint pain', 'swelling']
    """
    return _normalize(text)


# ──────────────────────────────────────────────────────────────────────
# 2.  retrieve_relevant_conditions
# ──────────────────────────────────────────────────────────────────────

def retrieve_relevant_conditions(
    symptoms_or_text: Union[str, List[str]],
    top_n: int = 5,
) -> List[dict]:
    """
    Retrieve disease candidates from the dataset, ranked by relevance
    to the given symptoms.

    Parameters
    ----------
    symptoms_or_text
        Either a raw natural-language string (will be normalized first)
        or a pre-normalized list of canonical symptom names.
    top_n
        Maximum number of candidates to return.

    Returns
    -------
    List of dicts, each containing:
        disease              – exact name from the CSV
        score                – composite relevance score (0–1)
        matched_symptoms     – which query symptoms matched
        unmatched_symptoms   – query symptoms NOT found in this disease
        co_occurrence_count  – rows where ALL query symptoms appear together
        co_occurrence_rate   – co_occurrence_count / total_records
        any_match_count      – rows where ANY query symptom appears
        total_records        – total rows for this disease
        supporting_frequencies – {symptom: frequency} for matched symptoms
    """
    kb = get_knowledge_base()

    # Accept raw text or pre-normalized list
    if isinstance(symptoms_or_text, str):
        query_symptoms = normalize_symptoms(symptoms_or_text)
    else:
        query_symptoms = list(symptoms_or_text)

    if not query_symptoms:
        return []

    results = []
    for disease, profile in kb.disease_profiles.items():
        info = _score_disease(query_symptoms, disease, profile)
        if info["score"] > 0:
            results.append(info)

    results.sort(key=lambda x: (-x["score"], x["disease"]))
    return results[:top_n]


def _score_disease(
    query_symptoms: List[str],
    disease: str,
    profile: dict,
) -> dict:
    """
    Score a single disease against the query symptoms.

    Scoring formula
    ---------------
    For multi-symptom queries (n ≥ 2):
        score = 0.50 × co_occurrence_rate
              + 0.30 × avg_symptom_frequency
              + 0.20 × match_ratio

    For single-symptom queries (n = 1):
        score = 0.70 × symptom_frequency
              + 0.30 × match_ratio

    co_occurrence_rate:   fraction of disease rows containing ALL query symptoms
    avg_symptom_frequency: mean of per-symptom frequencies in this disease
    match_ratio:          fraction of query symptoms present in this disease
    """
    total = profile["total_records"]
    symptom_rows = profile["symptom_rows"]
    freq_map = profile["symptom_frequencies"]

    query_set = frozenset(query_symptoms)

    # Which query symptoms appear in this disease at all?
    matched = [s for s in query_symptoms if s in freq_map]
    unmatched = [s for s in query_symptoms if s not in freq_map]
    match_ratio = len(matched) / len(query_symptoms)

    if not matched:
        return _empty_result(disease, query_symptoms, total)

    # Co-occurrence: rows where ALL query symptoms appear together
    co_occurrence_count = sum(
        1 for row_syms in symptom_rows if query_set.issubset(row_syms)
    )
    co_occurrence_rate = co_occurrence_count / total if total else 0.0

    # Any-match: rows where at least one query symptom appears
    any_match_count = sum(
        1 for row_syms in symptom_rows if query_set & row_syms
    )

    # Average symptom frequency for matched symptoms
    avg_freq = (
        sum(freq_map[s]["frequency"] for s in matched) / len(matched)
    )

    # Supporting frequencies dict
    supporting = {s: freq_map[s]["frequency"] for s in matched}

    # Composite score
    if len(query_symptoms) >= 2:
        score = (
            0.50 * co_occurrence_rate
            + 0.30 * avg_freq
            + 0.20 * match_ratio
        )
    else:
        score = 0.70 * avg_freq + 0.30 * match_ratio

    return {
        "disease": disease,
        "score": round(score, 4),
        "matched_symptoms": sorted(matched),
        "unmatched_symptoms": sorted(unmatched),
        "co_occurrence_count": co_occurrence_count,
        "co_occurrence_rate": round(co_occurrence_rate, 4),
        "any_match_count": any_match_count,
        "total_records": total,
        "supporting_frequencies": supporting,
    }


def _empty_result(disease: str, query_symptoms: List[str], total: int) -> dict:
    return {
        "disease": disease,
        "score": 0.0,
        "matched_symptoms": [],
        "unmatched_symptoms": sorted(query_symptoms),
        "co_occurrence_count": 0,
        "co_occurrence_rate": 0.0,
        "any_match_count": 0,
        "total_records": total,
        "supporting_frequencies": {},
    }


# ──────────────────────────────────────────────────────────────────────
# 3.  get_supporting_symptoms
# ──────────────────────────────────────────────────────────────────────

def get_supporting_symptoms(disease: str) -> Optional[dict]:
    """
    Return the full symptom profile for a disease.

    Returns
    -------
    dict with:
        disease          – disease name
        total_records    – number of rows in dataset
        symptoms         – list of {name, count, frequency} sorted by frequency desc
        symptom_count    – total unique symptoms for this disease
    or None if the disease is not found.
    """
    kb = get_knowledge_base()
    profile = kb.get_disease_profile(disease)
    if profile is None:
        return None

    symptoms_list = []
    for sym, info in profile["symptom_frequencies"].items():
        symptoms_list.append({
            "name": sym,
            "count": info["count"],
            "frequency": info["frequency"],
        })
    symptoms_list.sort(key=lambda x: -x["frequency"])

    return {
        "disease": disease,
        "total_records": profile["total_records"],
        "symptoms": symptoms_list,
        "symptom_count": len(symptoms_list),
    }


# ──────────────────────────────────────────────────────────────────────
# 4.  get_dataset_statistics
# ──────────────────────────────────────────────────────────────────────

def get_dataset_statistics() -> dict:
    """
    Return aggregate statistics about the loaded dataset.

    Returns
    -------
    dict with:
        total_records    – total rows across all CSV parts
        total_diseases   – number of unique diseases
        total_symptoms   – number of unique symptoms
        diseases         – sorted list of disease names
        symptoms         – sorted list of symptom names
        records_per_disease – {disease: row_count}
    """
    kb = get_knowledge_base()

    records_per_disease = {
        d: p["total_records"]
        for d, p in sorted(kb.disease_profiles.items())
    }

    return {
        "total_records": kb.total_records,
        "total_diseases": len(kb.all_diseases),
        "total_symptoms": len(kb.all_symptoms),
        "diseases": sorted(kb.all_diseases),
        "symptoms": sorted(kb.all_symptoms),
        "records_per_disease": records_per_disease,
    }
