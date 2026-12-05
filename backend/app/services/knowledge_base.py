"""
Medical Knowledge Base — loads and indexes the Healthcare CSV dataset.

Loads Healthcare_part_1/2/3.csv, validates identical columns,
combines into a single DataFrame, cleans missing values,
and builds searchable disease ↔ symptom frequency structures.

All disease names are preserved exactly as they appear in the CSV.
No diseases or symptoms are invented.
"""

import os
import math
import logging
import pandas as pd
from collections import defaultdict
from typing import Dict, List, Set, Optional, Tuple, FrozenSet

logger = logging.getLogger(__name__)

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ml", "data")

HEALTHCARE_FILES = [
    "Healthcare_part_1.csv",
    "Healthcare_part_2.csv",
    "Healthcare_part_3.csv",
]


class MedicalKnowledgeBase:
    """
    In-memory knowledge base built from the Healthcare CSV dataset.

    Structures built on load:
        disease_profiles   – per-disease symptom frequencies and record sets
        symptom_to_diseases – reverse index: symptom → {disease: count}
        symptom_idf        – inverse-document-frequency weight per symptom
    """

    def __init__(self):
        self.df: Optional[pd.DataFrame] = None
        self.disease_profiles: Dict[str, dict] = {}
        self.symptom_to_diseases: Dict[str, Dict[str, int]] = defaultdict(
            lambda: defaultdict(int)
        )
        self.symptom_idf: Dict[str, float] = {}
        self.all_symptoms: Set[str] = set()
        self.all_diseases: Set[str] = set()
        self.total_records: int = 0
        self._loaded = False

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    @property
    def is_loaded(self) -> bool:
        return self._loaded

    def load(self, data_dir: Optional[str] = None) -> None:
        """Load, validate, combine, clean, and index all CSV parts."""
        src = data_dir or DATA_DIR
        dfs: List[pd.DataFrame] = []

        for fname in HEALTHCARE_FILES:
            path = os.path.join(src, fname)
            if not os.path.exists(path):
                logger.warning(f"Dataset file not found: {path}. Skipping.")
                continue
            df = pd.read_csv(path)
            logger.info("Loaded %s: %d rows × %d cols", fname, len(df), len(df.columns))
            dfs.append(df)
        
        if not dfs:
            logger.warning("No dataset files were found. Initializing empty knowledge base.")
            self.df = pd.DataFrame(columns=["Disease", "Symptoms"])
            self._build_index()
            self._loaded = True
            return

        # ── Step 1: Validate columns match ──────────────────────────
        ref_cols = sorted(dfs[0].columns.tolist())
        for i, df in enumerate(dfs[1:], start=2):
            if sorted(df.columns.tolist()) != ref_cols:
                raise ValueError(
                    f"Column mismatch in Healthcare_part_{i}.csv: "
                    f"expected {ref_cols}, got {sorted(df.columns.tolist())}"
                )

        # ── Step 2: Combine ──────────────────────────────────────────
        combined = pd.concat(dfs, ignore_index=True)
        logger.info("Combined dataset: %d rows", len(combined))

        # ── Step 3: Clean missing values ────────────────────────────
        missing_before = int(combined[["Disease", "Symptoms"]].isnull().sum().sum())
        if missing_before > 0:
            logger.warning("Dropping %d rows with missing Disease/Symptoms", missing_before)
            combined = combined.dropna(subset=["Disease", "Symptoms"])

        # ── Step 4: Remove exact duplicate rows ─────────────────────
        before = len(combined)
        combined = combined.drop_duplicates()
        dupes_removed = before - len(combined)
        if dupes_removed:
            logger.info("Removed %d duplicate rows", dupes_removed)

        self.df = combined.reset_index(drop=True)
        self.total_records = len(self.df)

        # ── Step 5: Build index ─────────────────────────────────────
        self._build_index()
        self._loaded = True

        logger.info(
            "Knowledge base ready: %d diseases, %d symptoms, %d records",
            len(self.all_diseases),
            len(self.all_symptoms),
            self.total_records,
        )

    def get_disease_profile(self, disease: str) -> Optional[dict]:
        """Return the full profile for a disease, or None."""
        return self.disease_profiles.get(disease)

    def get_diseases_for_symptom(self, symptom: str) -> Dict[str, int]:
        """Return {disease: occurrence_count} for a single symptom."""
        return dict(self.symptom_to_diseases.get(symptom.lower().strip(), {}))

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _build_index(self) -> None:
        """Build all in-memory data structures from self.df."""
        disease_symptom_counts: Dict[str, Dict[str, int]] = defaultdict(
            lambda: defaultdict(int)
        )
        disease_record_count: Dict[str, int] = defaultdict(int)
        # Store each row's symptom set per disease for co-occurrence queries
        disease_rows: Dict[str, List[FrozenSet[str]]] = defaultdict(list)

        for _, row in self.df.iterrows():
            disease = str(row["Disease"]).strip()
            symptoms_raw = str(row["Symptoms"])

            # Parse comma-separated symptoms and normalize whitespace
            symptom_list = [
                s.strip().lower() for s in symptoms_raw.split(",") if s.strip()
            ]

            disease_record_count[disease] += 1
            disease_rows[disease].append(frozenset(symptom_list))

            for sym in symptom_list:
                self.all_symptoms.add(sym)
                disease_symptom_counts[disease][sym] += 1
                self.symptom_to_diseases[sym][disease] += 1

        self.all_diseases = set(disease_record_count.keys())

        # ── IDF per symptom (across diseases, not rows) ──────────────
        n_diseases = len(self.all_diseases)
        symptom_disease_freq: Dict[str, int] = defaultdict(int)
        for sym in self.all_symptoms:
            symptom_disease_freq[sym] = len(self.symptom_to_diseases[sym])

        for sym in self.all_symptoms:
            self.symptom_idf[sym] = math.log(
                (n_diseases + 1) / (1 + symptom_disease_freq[sym])
            )

        # ── Per-disease profiles ─────────────────────────────────────
        for disease in self.all_diseases:
            total = disease_record_count[disease]
            symptom_freq: Dict[str, dict] = {}
            for sym, count in disease_symptom_counts[disease].items():
                symptom_freq[sym] = {
                    "count": count,
                    "frequency": round(count / total, 4),
                }

            self.disease_profiles[disease] = {
                "total_records": total,
                "symptom_set": set(disease_symptom_counts[disease].keys()),
                "symptom_frequencies": symptom_freq,
                "symptom_rows": disease_rows[disease],
            }


# ── Singleton ──────────────────────────────────────────────────────────
_knowledge_base = MedicalKnowledgeBase()


def get_knowledge_base() -> MedicalKnowledgeBase:
    """Return the singleton knowledge base, loading it on first call."""
    if not _knowledge_base.is_loaded:
        _knowledge_base.load()
    return _knowledge_base
