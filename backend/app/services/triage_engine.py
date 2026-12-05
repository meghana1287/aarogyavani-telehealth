"""
Safety and Triage Engine

Implements an independent urgency evaluation and dynamic follow-up question system.
This layer evaluates explicit red flags from patient symptoms to determine urgency
(routine, needs_medical_review, urgent, emergency) independently of the predicted disease.
"""

import re
import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

# Urgency Levels
URGENCY_ROUTINE = "routine"
URGENCY_REVIEW = "needs_medical_review"
URGENCY_URGENT = "urgent"
URGENCY_EMERGENCY = "emergency"

# Mandatory Safety Disclaimer
TRIAGE_DISCLAIMER = (
    "AI cannot guarantee whether a condition is safe or dangerous. "
    "This triage evaluation is based on standard guidelines and is for informational purposes only. "
    "If you feel this is a medical emergency, please contact emergency services immediately."
)

# Regex patterns for symptom red flags
RED_FLAGS = {
    URGENCY_EMERGENCY: [
        r"severe difficulty breathing", r"can\'t breathe", r"shortness of breath", r"choking",
        r"severe chest pain", r"chest pressure", r"heart attack",
        r"loss of consciousness", r"passed out", r"fainted", r"fainting",
        r"stroke", r"face drooping", r"arm weakness", r"slurred speech", r"difficulty speaking",
        r"severe bleeding", r"uncontrollable bleeding", r"coughing up blood",
        r"severe allergic reaction", r"anaphylaxis", r"throat closing", r"swelling in face",
        r"suicid", r"kill myself",
        r"worst headache of my life", r"thunderclap headache",
        # Indic Emergency Red Flags (Marathi, Kannada, Hindi, Telugu)
        r"श्वास घेता येत नाही", r"छातीत तीव्र वेदना", r"हृदयविकाराचा झटका", r"बेशुद्ध", r"पक्षाघात", r"खूप रक्तस्त्राव", r"आत्महत्या",
        r"ಉಸಿರಾಡಲು ಕಷ್ಟ", r"ತೀವ್ರ ಎದೆ ನೋವು", r"ಹೃದಯಾಘಾತ", r"ಪ್ರಜ್ಞಾಹೀನ", r"ಪಾರ್ಶ್ವವಾಯು", r"ತೀವ್ರ ರಕ್ತಸ್ರಾವ", r"ಆತ್ಮಹತ್ಯೆ",
        r"सांस नहीं आ रही", r"सीने में तेज दर्द", r"दिल का दौरा", r"बेहोश", r"लकवा", r"खून बह रहा",
        r"ఊపిరి అందడం లేదు", r"గుండెపోటు", r"స్పృహ తప్పడం", r"తీవ్రమైన రక్తస్రావం"
    ],
    URGENCY_URGENT: [
        r"high fever", r"fever over 103", r"fever over 39",
        r"severe pain", r"extreme pain", r"unbearable pain",
        r"vomiting blood", r"blood in vomit",
        r"blood in stool", r"black stool",
        r"sudden weakness", r"sudden numbness",
        r"vision loss", r"sudden blindness", r"blurred vision",
        r"severe dehydration", r"can\'t keep fluids down",
        # Indic Urgent Red Flags
        r"खूप जास्त ताप", r"तीव्र वेदना", r"रक्ताची उलटी", r"शौचातून रक्त",
        r"ವಿಪರೀತ ಜ್ವರ", r"ತೀವ್ರ ನೋವು", r"ರಕ್ತ ವಾಂತಿ", r"ಮಲದಲ್ಲಿ ರಕ್ತ",
        r"तेज़ बुखार", r"असहनीय दर्द", r"उल्टी में खून", r"मल में खून",
        r"విపరీతమైన జ్వరం", r"తీవ్రమైన నొప్పి", r"రక్తపు వాంతులు"
    ],
    URGENCY_REVIEW: [
        r"moderate pain", r"pain getting worse",
        r"not going away", r"persistent",
        r"dizzy", r"lightheaded", r"vertigo",
        r"unexplained weight loss", r"night sweats",
        r"chronic fatigue"
    ]
}

# Pre-defined banks of highly relevant questions
# Questions are ordered roughly by clinical importance for triage
FOLLOW_UP_BANKS = {
    "headache": [
        "How long have you had it?",
        "How severe is it?",
        "Where is the pain?",
        "Is there nausea?",
        "Is there sensitivity to light?",
        "Do you have fever?",
        "Did it start suddenly?",
        "Any weakness or difficulty speaking?"
    ],
    "joint": [
        "Which joints?",
        "Pain?",
        "Redness/warmth?",
        "Duration?",
        "Morning stiffness?",
        "Fever?",
        "Injury?"
    ],
    "swelling": [
        "Where exactly is the swelling?",
        "Is it painful, red, or warm to the touch?",
        "Did it appear suddenly or gradually?",
        "Have you had any recent injuries to the area?"
    ],
    "fever": [
        "What is your highest temperature?",
        "How long have you had the fever?",
        "Are you experiencing chills, sweating, or body aches?",
        "Do you have a cough, sore throat, or runny nose?"
    ],
    "rash": [
        "Where is the rash located and has it spread?",
        "Is it itchy, painful, or blistering?",
        "Did it appear suddenly after taking a new medication or eating a specific food?",
        "Do you have a fever or swelling in your face/lips?"
    ],
    "stomach": [
        "Is the pain sharp, dull, or cramping?",
        "Where exactly in your stomach is the pain?",
        "Are you experiencing nausea, vomiting, or diarrhea?",
        "Have you noticed any blood in your stool or vomit?"
    ]
}

def evaluate_urgency(text: str) -> Dict[str, str]:
    """
    Evaluates the raw symptom text for explicit red flags.
    Returns the highest detected urgency level.
    """
    if not text:
        return {
            "urgency": URGENCY_ROUTINE,
            "reason": "No symptoms provided.",
            "disclaimer": TRIAGE_DISCLAIMER
        }

    text_lower = text.lower()
    
    # Check levels from highest to lowest severity
    for level in [URGENCY_EMERGENCY, URGENCY_URGENT, URGENCY_REVIEW]:
        for pattern in RED_FLAGS[level]:
            if re.search(pattern, text_lower):
                logger.info(f"Triage flag triggered: {level} due to pattern '{pattern}'")
                return {
                    "urgency": level,
                    "reason": f"Flagged for symptom pattern matching: '{pattern.replace(r'\\', '')}'",
                    "disclaimer": TRIAGE_DISCLAIMER
                }
                
    # Default if no red flags match
    return {
        "urgency": URGENCY_ROUTINE,
        "reason": "No explicit red flags detected in the symptom description.",
        "disclaimer": TRIAGE_DISCLAIMER
    }


def generate_follow_up_questions(text: str, detected_symptoms: List[str], max_questions: int = 4) -> List[str]:
    """
    Generates dynamic follow-up questions based on the detected symptoms and raw text.
    Returns a constrained list of the most useful questions to avoid overwhelming the patient.
    """
    questions = []
    seen_questions = set()
    
    text_lower = text.lower()
    
    # Map keywords to questions
    for key, q_list in FOLLOW_UP_BANKS.items():
        # Check if the key matches any detected canonical symptom
        match = any(key in sym.lower() for sym in detected_symptoms)
        # Also check raw text directly for broader coverage
        if match or key in text_lower:
            for q in q_list:
                if q not in seen_questions:
                    questions.append(q)
                    seen_questions.add(q)
                    
    # If we found nothing specific, use general useful questions
    if not questions:
        general_questions = [
            "How long have you been experiencing these symptoms?",
            "How severe are your symptoms on a scale of 1 to 10?",
            "Have your symptoms been getting better, worse, or staying the same?",
            "Are there any other symptoms you haven't mentioned?"
        ]
        questions.extend(general_questions)
        
    # Return only the most useful ones (limit to max_questions)
    return questions[:max_questions]
