"""
Tests for the Safety and Triage Engine.
Tests the independent urgency evaluation and follow-up question generation.
"""

import sys
import os
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "backend"))

from app.services.triage_engine import (
    evaluate_urgency,
    generate_follow_up_questions,
    URGENCY_EMERGENCY,
    URGENCY_URGENT,
    URGENCY_REVIEW,
    URGENCY_ROUTINE,
    TRIAGE_DISCLAIMER
)

# ═══════════════════════════════════════════════════════════════════════
# 1. Urgency Evaluation Tests
# ═══════════════════════════════════════════════════════════════════════

class TestUrgencyEvaluation:
    def test_emergency_red_flags(self):
        # Difficulty breathing
        res = evaluate_urgency("I have severe difficulty breathing")
        assert res["urgency"] == URGENCY_EMERGENCY
        assert "breathing" in res["reason"]
        
        # Chest pain
        res = evaluate_urgency("Severe chest pain since morning")
        assert res["urgency"] == URGENCY_EMERGENCY
        
        # Stroke symptoms
        res = evaluate_urgency("My father has slurred speech and arm weakness")
        assert res["urgency"] == URGENCY_EMERGENCY
        
        # Allergic reaction
        res = evaluate_urgency("I ate peanuts and now have a severe allergic reaction")
        assert res["urgency"] == URGENCY_EMERGENCY
        
        # Verify disclaimer is present
        assert TRIAGE_DISCLAIMER in res["disclaimer"]
        assert "AI cannot guarantee" in res["disclaimer"]

    def test_urgent_red_flags(self):
        # High fever
        res = evaluate_urgency("I am running a high fever of 104")
        assert res["urgency"] == URGENCY_URGENT
        
        # Severe pain
        res = evaluate_urgency("I have severe pain in my abdomen")
        assert res["urgency"] == URGENCY_URGENT
        
        # Vomiting blood
        res = evaluate_urgency("Started vomiting blood today")
        assert res["urgency"] == URGENCY_URGENT

    def test_needs_review_flags(self):
        res = evaluate_urgency("I have been dizzy for two days")
        assert res["urgency"] == URGENCY_REVIEW
        
        res = evaluate_urgency("Experiencing unexplained weight loss recently")
        assert res["urgency"] == URGENCY_REVIEW

    def test_routine_cases(self):
        # Standard cold
        res = evaluate_urgency("I have a runny nose and mild cough")
        assert res["urgency"] == URGENCY_ROUTINE
        assert "No explicit red flags" in res["reason"]
        
        # Mild joint pain
        res = evaluate_urgency("My knee hurts a bit after running")
        assert res["urgency"] == URGENCY_ROUTINE

        # Empty string
        res = evaluate_urgency("")
        assert res["urgency"] == URGENCY_ROUTINE

# ═══════════════════════════════════════════════════════════════════════
# 2. Dynamic Follow-Up Questions Tests
# ═══════════════════════════════════════════════════════════════════════

class TestFollowUpGeneration:
    def test_headache_questions(self):
        qs = generate_follow_up_questions("I have a bad headache", ["headache"], max_questions=4)
        assert len(qs) == 4
        # The first few questions in the headache bank should be selected
        assert "How long have you had it?" in qs
        assert "How severe is it?" in qs
        assert "Where is the pain?" in qs
        assert "Is there nausea?" in qs
        
        # Test max_questions limit
        qs2 = generate_follow_up_questions("headache", ["headache"], max_questions=2)
        assert len(qs2) == 2

    def test_joint_swelling_questions(self):
        qs = generate_follow_up_questions("swelling in joints", ["joint pain", "swelling"], max_questions=5)
        # Should pull from both "joint" and "swelling" banks
        assert len(qs) == 5
        assert "Which joints?" in qs
        assert "Pain?" in qs
        
    def test_fever_questions(self):
        qs = generate_follow_up_questions("I have a fever", ["fever"], max_questions=3)
        assert len(qs) == 3
        assert "What is your highest temperature?" in qs

    def test_general_fallback_questions(self):
        # Symptom not in banks
        qs = generate_follow_up_questions("My ear feels weird", ["ear pain"])
        assert len(qs) == 4
        assert "How long have you been experiencing these symptoms?" in qs
        assert "How severe are your symptoms on a scale of 1 to 10?" in qs
