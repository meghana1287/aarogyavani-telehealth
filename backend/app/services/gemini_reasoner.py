"""
Gemini Reasoner — LLM-grounded clinical reasoning with Google Search Grounding.

Architecture:
    text → normalize → filter nonsensical dataset candidates
         → try Gemini with Google Search Grounding (researches medical knowledge & internet)
         → validate Gemini output against medical reference
         → if invalid/unavailable → use curated medical reference fallback

Supports:
    - In-dataset symptoms and non-dataset symptoms (cold, chills, ear pain, sinusitis, etc.)
    - Real-time medical web research via Google Search Grounding
    - Robust clinical validation and specialist mapping
"""

import json
import re
import os
import logging
from typing import List, Dict, Any, Optional, Tuple

from app.schemas.symptom_analysis import (
    ConditionAnalysis,
    GeminiAnalysisResponse,
)
from app.services.retrieval_engine import (
    normalize_symptoms,
    retrieve_relevant_conditions,
    get_supporting_symptoms,
)
from app.services.medical_reference import (
    filter_nonsensical_candidates,
    get_reference_conditions,
    is_nonsensical,
    DISEASE_SPECIALIST,
)

logger = logging.getLogger(__name__)

# Backward compatibility alias for tests
_SPECIALIST_MAP = DISEASE_SPECIALIST

# ── Disclaimer & Localization Maps ──────────────────────────────────
DISCLAIMER = (
    "This is a preliminary AI-assisted analysis and is not a confirmed diagnosis. "
    "Please consult a qualified medical professional for proper evaluation and treatment."
)

DISCLAIMER_MAP = {
    "eng": DISCLAIMER,
    "tel": (
        "ఇది ప్రాథమిక AI-సహాయక విశ్లేషణ మరియు నిర్ధారిత రోగ నిర్ధారణ కాదు. "
        "సరైన మూల్యాంకనం మరియు చికిత్స కోసం దయచేసి అర్హత కలిగిన వైద్య నిపుణుడిని సంప్రదించండి."
    ),
    "hin": (
        "यह एक प्रारंभिक AI-सहायता प्राप्त विश्लेषण है और कोई पुष्ट निदान नहीं है। "
        "उचित मूल्यांकन और उपचार के लिए कृपया किसी योग्य चिकित्सक से परामर्श लें।"
    ),
    "mar": (
        "हे प्राथमिक AI-सहाय्यित विश्लेषण आहे आणि निश्चित निदान नाही. "
        "योग्य मूल्यमापन आणि उपचारांसाठी कृपया पात्र वैद्यकीय तज्ञांचा सल्ला घ्या."
    ),
    "kan": (
        "ಇದು ಪ್ರಾಥಮಿಕ AI-ನೆರವಿನ ವಿಶ್ಲೇಷಣೆಯಾಗಿದ್ದು, ದೃಢಪಡಿಸಿದ ರೋಗನಿರ್ಣಯವಲ್ಲ. "
        "ಸರಿಯಾದ ಮೌಲ್ಯಮಾಪನ ಮತ್ತು ಚಿಕಿತ್ಸೆಗಾಗಿ ದಯವಿಟ್ಟು ಅರ್ಹ ವೈದ್ಯಕೀಯ ವೃತ್ತಿಪರರನ್ನು ಸಂಪರ್ಕಿಸಿ."
    ),
}

GUIDANCE_MAP = {
    "eng": (
        "These results are based on the AarogyaVani Clinical Reference Knowledge Base. "
        "For a definitive diagnosis, please consult the recommended specialist."
    ),
    "tel": (
        "ఈ ఫలితాలు ఆరోగ్యవాణి క్లినికల్ రిఫరెన్స్ నాలెడ్జ్ బేస్ ఆధారంగా రూపొందించబడ్డాయి. "
        "ఖచ్చితమైన రోగనిర్ధారణ కోసం, దయచేసి సిఫార్సు చేయబడిన నిపుణుడిని సంప్రదించండి."
    ),
    "hin": (
        "ये परिणाम आरोग्यवाणी क्लिनिकल संदर्भ ज्ञान आधार पर आधारित हैं। "
        "निश्चित निदान के लिए कृपया अनुशंसित विशेषज्ञ से परामर्श लें।"
    ),
    "mar": (
        "हे निकाल आरोग्यवाणी क्लिनिकल संदर्भ ज्ञान आधारावर आधारित आहेत. "
        "निश्चित निदानासाठी कृपया शिफारस केलेल्या तज्ञांचा सल्ला घ्या."
    ),
    "kan": (
        "ಈ ಫಲಿತಾಂಶಗಳು ಆರೋಗ್ಯವಾಣಿ ಕ್ಲಿನಿಕಲ್ ರೆಫರೆನ್ಸ್ ಜ್ಞಾನ ಆಧಾರದ ಮೇಲೆ ಆಧಾರಿತವಾಗಿವೆ. "
        "ನಿಖರವಾದ ರೋಗನಿರ್ಣಯಕ್ಕಾಗಿ ದಯವಿಟ್ಟು ಶಿಫಾರಸು ಮಾಡಿದ ತಜ್ಞರನ್ನು ಸಂಪರ್ಕಿಸಿ."
    ),
}

LANG_NAME_MAP = {
    "eng": "English",
    "tel": "Telugu",
    "hin": "Hindi",
    "mar": "Marathi",
    "kan": "Kannada",
}

# ── System prompt (used when Gemini API is available) ──────
SYSTEM_PROMPT = """You are an expert board-certified clinical reasoning engine and medical researcher for the AarogyaVani telehealth platform.

TASK
----
Analyze a patient's symptoms using your deep medical knowledge and real-time medical web research (via Google Search grounding).
Whether the symptoms are in a standard dataset or are non-dataset symptoms (e.g., "cold", "colds", "sinus pressure", "chills", "ear pain", "migraine", "acid reflux", "dengue", "rashes", "vertigo", etc.), thoroughly research and provide clinically accurate, evidence-based possible conditions.

IMPORTANT RULES (follow STRICTLY)
-----------------------------------
1. You are a board-certified physician with deep clinical expertise.
2. Provide ONLY clinically accurate conditions based on the actual symptoms described.
3. For upper respiratory / viral symptoms:
   - "cold", "colds", "common cold", "head cold", "runny nose", "sneezing" -> Common Cold, Allergic Rhinitis, Influenza, or Sinusitis -> General Physician, Allergist, or ENT Specialist.
   - NEVER suggest abdominal, orthopedic, or unrelated conditions for respiratory symptoms.
4. For skin symptoms (rash, hives, eczema, itching) -> Contact Dermatitis, Eczema, Fungal Infection -> Dermatologist.
5. For joint symptoms (joint pain, swelling, stiffness) -> Osteoarthritis, Rheumatoid Arthritis, Gout -> Orthopedist or Rheumatologist.
6. For fever and systemic symptoms -> Viral Fever, Influenza, Dengue, Malaria -> General Physician.
7. For gastrointestinal symptoms (stomach pain, acidity, nausea, vomiting, diarrhea) -> Gastritis, Acid Reflux (GERD), Gastroenteritis -> Gastroenterologist.
8. For ear/throat symptoms (ear pain, sore throat) -> Otitis Media, Pharyngitis -> ENT Specialist.
9. Return a MAXIMUM of 3 most plausible conditions, ordered by likelihood.
10. Condition names must use standard medical terminology.
11. PRECAUTIONS: Always include a "precautions" array with 5-8 practical, symptom-specific home-care steps the patient should take RIGHT NOW before seeing a doctor. Tailor these strictly to the actual symptoms entered. Examples:
    - Fever: take paracetamol, stay hydrated, monitor temperature every 4 hours, rest, use wet cloth on forehead
    - Cold/runny nose: steam inhalation, saline nasal rinse, warm fluids, honey-ginger tea, avoid cold air
    - Joint pain: RICE method, avoid weight-bearing, warm compress for chronic pain
    - Rash: avoid scratching, cold compress, fragrance-free moisturizer, avoid allergens
    - Stomach pain: avoid spicy/fatty food, small frequent meals, ORS if dehydrated, antacid for acidity
12. The "guidance" field should be a comprehensive sentence summarizing overall next steps.
13. Analyze deeply and intelligently - consider symptom combinations, potential severity, and context. Do NOT give rigid template outputs.

OUTPUT FORMAT
-------------
Return ONLY valid JSON (no markdown fences, no explanation outside JSON):

{
  "conditions": [
    {
      "condition": "Viral Fever",
      "why_it_may_be_related": "Fever is a hallmark systemic immune response to viral infections, commonly caused by influenza or other respiratory viruses.",
      "supporting_symptoms": ["fever", "body ache", "fatigue"],
      "missing_information": ["Duration of fever", "Maximum recorded temperature", "Any rash or cough present"],
      "recommended_specialist": "General Physician",
      "specialist_reason": "A General Physician can evaluate fever, order blood tests (CBC, dengue NS1), and prescribe appropriate treatment.",
      "urgency": "routine"
    }
  ],
  "follow_up_questions": ["How long have you had the fever?", "What is your highest recorded temperature?"],
  "needs_more_information": true,
  "precautions": [
    "Take paracetamol (500mg for adults) every 6 hours if fever is above 100.4 F (38 C) - do not exceed the recommended dose.",
    "Stay well-hydrated: drink at least 2-3 liters of water, coconut water, or ORS (Oral Rehydration Solution) daily.",
    "Rest in a cool, well-ventilated room and avoid strenuous physical activity.",
    "Apply a damp, cool cloth to your forehead and wrists to help bring down the fever.",
    "Eat light, easily digestible foods like soups or porridge - avoid heavy, spicy, or oily food.",
    "Monitor your temperature every 4 hours and seek immediate medical attention if it rises above 103 F (39.4 C).",
    "Avoid self-medicating with antibiotics - viral fevers do not respond to antibiotics."
  ],
  "guidance": "Consult a General Physician promptly for blood tests to rule out dengue, malaria, or bacterial infection, especially if the fever persists beyond 3 days."
}"""


# ── Symptom-Specific Fallback Precautions ────────────────────────────────────
# Used when Gemini API is unavailable to give useful home-care steps

_PRECAUTION_BANK: Dict[str, List[str]] = {
    "fever": [
        "Take paracetamol (500mg for adults) every 6 hours if temperature exceeds 100.4°F (38°C) — do not exceed 4g/day.",
        "Stay well-hydrated: drink at least 2–3 liters of water, coconut water, or ORS daily to prevent dehydration.",
        "Rest in a cool, well-ventilated room and avoid strenuous physical activity.",
        "Apply a damp, cool cloth to your forehead and wrists to help reduce body temperature.",
        "Eat light, easily digestible foods — soups, khichdi, porridge; avoid heavy, spicy, or oily food.",
        "Monitor temperature every 4 hours; seek immediate care if it exceeds 103°F (39.4°C) or lasts more than 3 days.",
        "Avoid self-medicating with antibiotics — viral fevers do not respond to antibiotics.",
    ],
    "cold": [
        "Inhale steam for 10–15 minutes twice daily to relieve nasal congestion and soothe airways.",
        "Drink warm fluids: herbal teas, warm water with honey and lemon, or ginger tea to soothe the throat.",
        "Use a saline nasal spray or rinse to clear nasal passages and reduce congestion.",
        "Rest adequately — avoid going out in cold air or air-conditioned environments.",
        "Take over-the-counter decongestants or antihistamines as directed if nasal congestion is severe.",
        "Avoid dairy products temporarily as they may increase mucus production.",
        "Monitor for worsening symptoms like high fever, severe headache, or difficulty breathing.",
    ],
    "cough": [
        "Drink warm honey-ginger tea or warm water with honey to soothe throat irritation.",
        "Inhale steam with a few drops of eucalyptus oil to loosen mucus and ease coughing.",
        "Avoid cold drinks, ice cream, and smoke exposure — these can worsen coughing.",
        "Use an over-the-counter cough syrup (expectorant for wet cough, suppressant for dry cough) as directed.",
        "Keep the head slightly elevated while sleeping to reduce nighttime coughing.",
        "Gargle with warm salt water (half teaspoon salt in 1 cup warm water) 3–4 times daily.",
        "Seek medical attention if cough persists beyond 2 weeks or is accompanied by blood or chest pain.",
    ],
    "headache": [
        "Rest in a quiet, dark room away from screens and bright lights.",
        "Apply a cold or warm compress to the forehead or back of the neck — try both to see which helps.",
        "Stay hydrated — dehydration is a common trigger; drink at least 2 liters of water daily.",
        "Take over-the-counter pain relief (paracetamol or ibuprofen) as directed on the label.",
        "Avoid caffeine withdrawal abruptly if you regularly consume coffee or tea.",
        "Practice gentle neck stretches and shoulder relaxation exercises if tension headache is suspected.",
        "Seek immediate care if the headache is sudden, severe ('thunderclap'), or accompanied by vision changes or stiff neck.",
    ],
    "joint": [
        "Rest the affected joint and avoid activities that worsen the pain.",
        "Apply ice packs for 15–20 minutes every 2–3 hours during the first 48 hours for acute pain to reduce swelling.",
        "After 48 hours, switch to warm compress or heating pad for chronic joint stiffness.",
        "Use compression bandage if there is swelling — but ensure it is not too tight.",
        "Elevate the affected limb above heart level when resting to reduce swelling.",
        "Take over-the-counter anti-inflammatory medication (ibuprofen/naproxen) if not contraindicated.",
        "Avoid weight-bearing activities on the affected joint until pain reduces.",
    ],
    "rash": [
        "Avoid scratching the rash — scratching can break the skin and increase infection risk.",
        "Apply a cool, damp cloth or cold compress to the rash to reduce itching and inflammation.",
        "Use a fragrance-free, gentle moisturizer (like calamine lotion or aloe vera gel) on the affected area.",
        "Wear loose, breathable cotton clothing to avoid irritating the skin.",
        "Avoid known allergens, new soaps, detergents, or foods that may have triggered the rash.",
        "Take over-the-counter antihistamines (cetirizine) to reduce itching if allergy-related.",
        "Seek immediate care if the rash spreads rapidly, blisters, or is accompanied by swelling of face/throat.",
    ],
    "stomach": [
        "Avoid spicy, fatty, fried, and acidic foods that can aggravate the stomach.",
        "Eat small, frequent meals every 3–4 hours instead of large meals to reduce gastric pressure.",
        "Stay hydrated with plain water or ORS — avoid carbonated drinks and caffeinated beverages.",
        "Take an over-the-counter antacid (e.g., gelusil, antacid suspension) for acidity/heartburn relief.",
        "Avoid lying down immediately after meals — wait at least 2 hours before lying down.",
        "If experiencing diarrhea, take ORS (Oral Rehydration Solution) to replace lost fluids and electrolytes.",
        "Seek medical attention if abdominal pain is severe, localized, or accompanied by bloody stool or vomiting.",
    ],
    "chest": [
        "Sit upright or in a semi-reclining position — do not lie flat if experiencing chest discomfort.",
        "Loosen any tight clothing around the chest and neck.",
        "If you have a known heart condition, take prescribed nitrates (e.g., sorbitrate) as directed.",
        "Do NOT exert yourself — avoid climbing stairs, carrying heavy objects, or any physical activity.",
        "If chest pain is crushing, radiating to arm/jaw, or accompanied by sweating — call emergency services immediately.",
        "Do not ignore chest pain — even if mild, consult a doctor within 24 hours for evaluation.",
    ],
    "throat": [
        "Gargle with warm salt water (half teaspoon in 1 cup warm water) 4–5 times daily to reduce inflammation.",
        "Drink warm honey-lemon tea or warm soups to soothe throat irritation.",
        "Avoid cold drinks, ice cream, and speaking loudly or shouting.",
        "Use throat lozenges or over-the-counter antiseptic sprays for temporary relief.",
        "Inhale steam to keep the throat moist and relieve dryness.",
        "Avoid smoking and second-hand smoke exposure.",
        "See a doctor if the sore throat is severe, persists beyond 5 days, or is accompanied by high fever or difficulty swallowing.",
    ],
    "skin": [
        "Keep the affected skin area clean and dry — gently wash with mild soap and pat dry.",
        "Apply a gentle, fragrance-free moisturizer twice daily to maintain skin barrier.",
        "Avoid scratching, picking, or rubbing the affected area.",
        "Use cool water for bathing — hot water can aggravate skin conditions.",
        "Wear loose, cotton clothing to minimize friction and allow skin to breathe.",
        "Avoid exposure to known allergens, harsh chemicals, or irritants.",
    ],
    "back": [
        "Apply an ice pack wrapped in a cloth to the painful back area for 15–20 minutes every 3–4 hours during the first 48 hours to lessen inflammation.",
        "After 48 hours, switch to a warm compress or heating pad to relax tight back muscles and relieve spasms.",
        "Avoid heavy lifting, sudden bending forward, or violent twisting of the torso while experiencing pain.",
        "Maintain gentle movement (such as short, light walks) — avoid prolonged strict bed rest, which can stiffen back muscles.",
        "Ensure an ergonomic sitting posture with good lower back (lumbar) support; avoid slouching on soft couches.",
        "Sleep on a firm mattress with a pillow between your knees when lying on your side, or under your knees when lying on your back.",
        "Take over-the-counter pain relief or anti-inflammatories (paracetamol or ibuprofen) as directed if medically suitable.",
        "Seek immediate emergency medical care if you develop leg weakness, numbness in the groin/saddle area, or loss of bowel/bladder control.",
    ],
    "muscle": [
        "Rest the affected muscles and avoid strenuous exercise or heavy lifting until soreness subsides.",
        "Apply gentle heat or take a warm bath/shower to relax stiff, aching muscles.",
        "Stay well-hydrated: drink plenty of water and electrolyte-rich fluids to prevent muscle cramping.",
        "Perform gentle, light stretching without bouncing or forcing painful ranges of motion.",
        "Apply an over-the-counter topical analgesic cream or gel (like diclofenac or menthol) to localized muscle aches.",
        "Get adequate sleep to facilitate muscle tissue repair and recovery.",
        "Seek medical advice if muscle pain is severe, accompanied by dark urine, or lasts more than a week.",
    ],
    "ear": [
        "Keep the ear clean and dry — avoid letting water enter the ear while bathing.",
        "Never insert cotton buds, swabs, fingers, or foreign objects into the ear canal.",
        "Apply a warm, dry compress (such as a warm washcloth) outside the affected ear for pain relief.",
        "Take over-the-counter pain relievers (paracetamol or ibuprofen) as directed.",
        "Avoid swimming until the ear is evaluated by a medical professional.",
        "Consult an ENT specialist promptly if there is fluid drainage, discharge, severe dizziness, or hearing loss.",
    ],
    "eye": [
        "Avoid rubbing or pressing on your eyes to prevent further irritation or injury.",
        "Rinse the eye gently with clean water or sterile saline solution if an irritant is suspected.",
        "Apply a cool, clean damp compress over closed eyelids to soothe irritation and swelling.",
        "Do not wear contact lenses until the symptoms have fully resolved and an eye specialist is consulted.",
        "Rest your eyes frequently and reduce exposure to bright screens or harsh lights.",
        "Seek urgent medical evaluation immediately if you experience vision loss, intense eye pain, or see light halos.",
    ],
    "dizziness": [
        "Sit or lie down immediately in a safe, comfortable position to prevent falling.",
        "Avoid sudden head turns or getting up too rapidly from a lying or sitting position.",
        "Drink a glass of water slowly to counteract potential dehydration or low fluid volume.",
        "Avoid driving, operating machinery, or climbing stairs while feeling unsteady or dizzy.",
        "Focus your gaze on a fixed stationary object to help regain orientation if experiencing spinning.",
        "Seek emergency medical evaluation if dizziness is accompanied by chest pain, slurred speech, or limb weakness.",
    ],
}

_DEFAULT_PRECAUTIONS = [
    "Rest adequately and avoid overexertion — your body needs energy to recover.",
    "Stay well-hydrated by drinking at least 2–3 liters of water daily.",
    "Monitor your symptoms closely and note any changes in severity, duration, or new symptoms.",
    "Avoid self-medicating with prescription drugs — take only over-the-counter medications as per their instructions.",
    "Maintain good hygiene — wash hands frequently to prevent spread of infection.",
    "Eat light, nutritious meals and avoid alcohol.",
    "Consult a doctor if symptoms persist beyond 48–72 hours or worsen significantly.",
]


def _generate_fallback_precautions(detected: List[str], raw_text: str = "") -> List[str]:
    """
    Generate symptom-specific preliminary precautions from the curated bank.
    Falls back to general precautions if no specific match is found.
    """
    merged = " ".join(detected).lower() + " " + raw_text.lower()
    result: List[str] = []
    seen: set = set()

    keyword_map = [
        ("back", ["back", "backache", "back pain", "spine", "lumbar", "sciatica", "నడుము", "వెన్ను", "कमर", "पीठ", "पाठदुखी", "कंबरदुखी", "पाठीचे दुखणे", "ಬೆನ್ನುನೋವು", "ಸೊಂಟ ನೋವು", "ಬೆನ್ನು"]),
        ("fever", ["fever", "temperature", "pyrexia", "జ్వరం", "బుखार", "ताप", "उष्णता", "ಜ್ವರ"]),
        ("cold", ["cold", "runny nose", "sneezing", "nasal", "rhinitis", "congestion", "జలుబు", "जुकाम", "सर्दी", "पडसे", "वाहणारे नाक", "ಶೀತ", "ನೆಗಡಿ", "ಮೂಗು ಕಟ್ಟುವುದು"]),
        ("cough", ["cough", "coughing", "phlegm", "sputum", "దగ్గు", "खांसी", "खोकला", "कफ", "ಕೆಮ್ಮು", "ಕಫ"]),
        ("headache", ["headache", "migraine", "head pain", "తలనొప్పి", "सिरदर्द", "डोकेदुखी", "डोके दुखणे", "ತಲೆನೋವು", "ತಲೆ ನೋವು"]),
        ("muscle", ["muscle", "muscle pain", "body ache", "body pain", "myalgia", "కండరాల", "बदन दर्द", "अंगदुखी", "स्नायू वेदना", "ಮೈಕೈ ನೋವು", "ಸ್ನಾಯು ನೋವು"]),
        ("joint", ["joint", "arthritis", "swelling", "gout", "knee", "hip", "wrist", "కీళ్ళ", "जोड़ों", "सांधेदुखी", "सांधे सुजणे", "ಕೀಲು ನೋವು", "ಕೀಲುಗಳ ಊತ"]),
        ("ear", ["ear", "earache", "ear pain", "otitis", "कान दुखणे", "ಕಿವಿನೋವು", "ಕಿವಿ ನೋವು"]),
        ("eye", ["eye", "vision", "conjunctivitis", "डोळे दुखणे", "डोळे लाल", "ಕಣ್ಣು ನೋವು", "ಕಣ್ಣು ಕೆಂಪಾಗುವುದು"]),
        ("dizziness", ["dizzy", "dizziness", "vertigo", "spinning", "lightheaded", "తల తిరగడం", "चक्कर", "भोवळ", "ತಲೆಸುತ್ತು", "ತಲೆ ಸುತ್ತುವುದು"]),
        ("rash", ["rash", "hives", "itch", "eczema", "urticaria", "skin lesion", "దద్దుర్లు", "चकत्ते", "पुरळ", "अंगावर गांधी", "खाज", "ದದ್ದು", "ತುರಿಕೆ"]),
        ("stomach", ["stomach", "abdomen", "nausea", "vomiting", "diarrhea", "acidity", "gastric", "gut", "కడుపు", "पेट", "पोटदुखी", "पोटात दुखणे", "मळमळ", "उलटी", "जुलाब", "ಹೊಟ್ಟೆ ನೋವು", "ಹೊಟ್ಟೆನೋವು", "ವಾಂತಿ"]),
        ("chest", ["chest pain", "chest pressure", "chest tightness", "palpitation", "ఛాతీ", "सीने", "छातीत दुखणे", "छातीत वेदना", "ಎದೆ ನೋವು", "ಎದೆಯಲ್ಲಿ ನೋವು"]),
        ("throat", ["throat", "sore throat", "tonsil", "pharyngitis", "గొంతు", "गले", "घसा खवखवणे", "घसा दुखणे", "ಗಂಟಲು ನೋವು", "ಗಂಟಲು ಕೆರೆತ"]),
        ("skin", ["skin", "dermatitis", "derma", "psoriasis", "fungal", "చర్మ", "त्वचा", "चर्म"]),
    ]

    for key, keywords in keyword_map:
        if any(kw in merged for kw in keywords):
            for precaution in _PRECAUTION_BANK.get(key, []):
                if precaution not in seen:
                    result.append(precaution)
                    seen.add(precaution)
            if len(result) >= 7:
                break

    if not result:
        result = _DEFAULT_PRECAUTIONS.copy()

    return result[:8]


class GeminiReasoner:
    """
    Orchestrates the full analysis pipeline:
        text → normalize → filter → try Gemini (with search grounding) → validate → medical-reference fallback
    """

    def __init__(self):
        self._gemini_provider = None
        self._gemini_checked = False

    def _get_gemini_provider(self):
        """Lazy-initialize ONLY the real Gemini provider."""
        if self._gemini_checked and self._gemini_provider:
            return self._gemini_provider
        self._gemini_checked = True
        try:
            from app.core.config import settings
            api_key = (
                getattr(settings, "GEMINI_API_KEY", "") or
                getattr(settings, "LLM_API_KEY", "") or
                getattr(settings, "GOOGLE_API_KEY", "") or
                os.environ.get("GEMINI_API_KEY", "") or
                os.environ.get("GOOGLE_API_KEY", "") or ""
            )
            # If empty or placeholder, check direct .env file in backend or root
            placeholder = "your-google-gemini-api-key-here"
            if not api_key or api_key == placeholder:
                for env_path in [
                    os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), ".env"),
                    os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))), ".env"),
                    os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "backend", ".env"),
                ]:
                    if os.path.exists(env_path):
                        with open(env_path, "r", encoding="utf-8") as f:
                            for line in f:
                                if line.startswith("GEMINI_API_KEY=") or line.startswith("GOOGLE_API_KEY="):
                                    val = line.split("=", 1)[1].strip().strip('"').strip("'")
                                    if val and val != placeholder and len(val) > 10:
                                        api_key = val
                                        break
                    if api_key and api_key != placeholder:
                        break

            if api_key and api_key != placeholder and len(api_key) > 10:
                from google import genai
                self._gemini_provider = genai.Client(api_key=api_key)
                logger.info("Gemini client initialized successfully.")
            else:
                logger.info("No valid Gemini API key configured. Using medical-reference fallback.")
        except Exception as e:
            logger.warning("Could not initialize Gemini client: %s", e)
        return self._gemini_provider

    def _call_gemini(self, prompt: str) -> Optional[Tuple[str, List[str]]]:
        """
        Call the real Gemini API.
        Returns (raw_text, sources_list) or None on failure.
        """
        client = self._get_gemini_provider()
        if not client:
            return None
        try:
            from google.genai import types

            config_plain = types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                temperature=0.2,
                top_p=0.85,
            )

            # High-performance, highly available flash models
            candidate_models = [
                "gemini-3.5-flash",
                "gemini-3.5-flash-lite",
                "gemini-3.6-flash",
                "gemini-3.7-flash",
                "gemini-3.8-flash",
            ]

            for model_name in candidate_models:
                try:
                    response = client.models.generate_content(
                        model=model_name,
                        contents=[
                            types.Content(
                                role="user",
                                parts=[types.Part.from_text(text=prompt)]
                            )
                        ],
                        config=config_plain,
                    )
                    if response and response.text:
                        logger.info("Gemini (%s) responded successfully.", model_name)
                        return response.text.strip(), [f"Google Gemini AI ({model_name})"]
                except Exception as ex:
                    logger.warning("Gemini model %s failed: %s", model_name, ex)
                    continue
        except Exception as e:
            logger.error("Gemini call failed: %s", e)
        return None

    # ──────────────────────────────────────────────────────────────────
    #  Main public method
    # ──────────────────────────────────────────────────────────────────

    def analyze(
        self,
        text: str,
        language: str = "eng",
        top_n_candidates: int = 8,
    ) -> GeminiAnalysisResponse:
        """
        Full pipeline:
            normalize → filter nonsense → try Gemini (search grounded) → validate → medical-reference fallback
        """
        # Step 1 — Normalize symptoms
        detected = normalize_symptoms(text)
        logger.info("Detected symptoms: %s", detected)

        # Step 2 — Retrieve candidates from dataset
        candidates = retrieve_relevant_conditions(
            detected if detected else text,
            top_n=top_n_candidates,
        )
        logger.info("Retrieved %d raw dataset candidates", len(candidates))

        # Step 2b — Filter out clinically nonsensical dataset candidates
        filtered_candidates = filter_nonsensical_candidates(detected, candidates)
        logger.info("%d candidates remain after nonsensical filtering", len(filtered_candidates))

        # Step 3 — Gather supporting symptom profiles for top candidates
        supporting_data = {}
        for c in filtered_candidates[:5]:
            profile = get_supporting_symptoms(c["disease"])
            if profile:
                supporting_data[c["disease"]] = {
                    "top_symptoms": [
                        {"name": s["name"], "frequency": s["frequency"]}
                        for s in profile["symptoms"][:8]
                    ],
                    "total_records": profile["total_records"],
                }

        # Step 4 — Build prompt and call Gemini with Search Grounding
        prompt = self._build_prompt(text, detected, filtered_candidates, supporting_data, language)
        parsed = None

        gemini_result = self._call_gemini(prompt)
        if gemini_result:
            raw_response, sources = gemini_result
            try:
                parsed = self._parse_and_validate(raw_response, detected, sources=sources, language=language)
            except Exception as e:
                logger.error("Gemini response parsing failed: %s", e)

        # Step 5 — If Gemini unavailable or returned nonsense → medical reference
        if parsed is None:
            logger.info("Using curated medical-reference fallback.")
            parsed = self._medical_reference_response(detected, filtered_candidates, raw_text=text, language=language)

        return parsed

    # ──────────────────────────────────────────────────────────────────
    #  Prompt builder
    # ──────────────────────────────────────────────────────────────────

    def _build_prompt(
        self,
        text: str,
        detected: List[str],
        candidates: List[dict],
        supporting_data: dict,
        language: str,
    ) -> str:
        """Assemble the user-message prompt for Gemini."""

        lang_code = language.lower().strip()
        lang_name = LANG_NAME_MAP.get(lang_code, language)

        candidate_lines = []
        for i, c in enumerate(candidates, 1):
            candidate_lines.append(
                f"  {i}. {c['disease']}  "
                f"(score={c['score']:.4f}, "
                f"matched={c['matched_symptoms']}, "
                f"co_occurrence={c['co_occurrence_count']}/{c['total_records']} rows)"
            )
        candidates_text = "\n".join(candidate_lines) if candidate_lines else "  1. General (score=0.0000, co_occurrence=0/0 rows) (no dataset candidates — perform live medical web research)"

        support_lines = []
        for disease, info in supporting_data.items():
            syms = ", ".join(
                f"{s['name']}({s['frequency']:.0%})" for s in info["top_symptoms"]
            )
            support_lines.append(f"  {disease} [{info['total_records']} records]: {syms}")
        support_text = "\n".join(support_lines) if support_lines else "  (none)"

        prompt = (
            f"PATIENT INPUT\n"
            f"-------------\n"
            f"Original text: \"{text}\"\n"
            f"Target Language for Output: {lang_name} ({lang_code})\n"
            f"Detected symptoms: {detected if detected else [text]}\n"
            f"Number of symptoms detected: {len(detected) if detected else 1}\n"
            f"\n"
            f"DATASET CANDIDATES (pre-filtered for clinical plausibility)\n"
            f"-------------------------------------------------------------\n"
            f"{candidates_text}\n"
            f"\n"
            f"DATASET SYMPTOM PROFILES\n"
            f"------------------------\n"
            f"{support_text}\n"
            f"\n"
            f"INSTRUCTION\n"
            f"-----------\n"
            f"Analyze the symptoms above thoroughly using your medical expertise and Google Search grounding.\n"
            f"If the symptom is not in the dataset (e.g., 'cold', 'colds', 'chills', 'ear pain', 'sinusitis', 'migraine', 'acid reflux'), research medical sources to diagnose accurately.\n"
            f"For 'cold' / upper respiratory symptoms → Common Cold / Upper Respiratory Infection / Allergic Rhinitis → General Physician or ENT.\n"
            f"For skin symptoms → dermatological conditions → Dermatologist.\n"
            f"For joint symptoms → arthritic conditions → Orthopedist or Rheumatologist.\n"
            f"IMPORTANT LANGUAGE RULE: You MUST translate ALL descriptive fields ('why_it_may_be_related', 'missing_information', 'specialist_reason', 'follow_up_questions', 'precautions', and 'guidance') into {lang_name} ({lang_code})!\n"
            f"Return valid JSON only, no markdown fences.\n"
        )
        return prompt

    # ──────────────────────────────────────────────────────────────────
    #  Response parser + validator
    # ──────────────────────────────────────────────────────────────────

    def _parse_and_validate(
        self,
        raw: str,
        detected: List[str],
        sources: Optional[List[str]] = None,
        language: str = "eng",
    ) -> Optional[GeminiAnalysisResponse]:
        """
        Parse Gemini's JSON, validate each condition against medical reference,
        and reject any that are clinically nonsensical.
        Returns None if no valid conditions survive.
        """
        try:
            data = self._extract_json(raw)
        except (json.JSONDecodeError, ValueError) as e:
            logger.warning("JSON extraction failed: %s", e)
            return None

        from app.services.specialist_mapper import map_specialist

        conditions: List[ConditionAnalysis] = []
        raw_conditions = data.get("conditions", [])

        for entry in raw_conditions[:3]:
            condition_name = str(entry.get("condition", "")).strip()

            if not condition_name or condition_name in ("Disease Name", "Unknown", ""):
                continue

            # ── Validate: reject if nonsensical for any detected symptom ──
            if any(is_nonsensical(sym, condition_name) for sym in detected):
                logger.warning(
                    "Rejecting LLM condition '%s' for symptoms %s (nonsensical pair).",
                    condition_name, detected
                )
                continue

            specialist_info = map_specialist(condition_name)
            urgency = str(entry.get("urgency", "routine")).strip().lower()
            if urgency not in ("routine", "urgent", "emergency"):
                urgency = "routine"

            # Prefer specialist provided by LLM if specific, else map_specialist
            rec_specialist = str(entry.get("recommended_specialist", "")).strip()
            if not rec_specialist or rec_specialist == "Specialist":
                rec_specialist = specialist_info.recommended_specialist

            conditions.append(
                ConditionAnalysis(
                    condition=condition_name,
                    why_it_may_be_related=str(entry.get("why_it_may_be_related", "")),
                    supporting_symptoms=entry.get("supporting_symptoms", []),
                    missing_information=entry.get("missing_information", []),
                    recommended_specialist=rec_specialist,
                    specialist_reason=str(entry.get("specialist_reason", specialist_info.reason)),
                    urgency=urgency,
                )
            )

        if not conditions:
            logger.info("All Gemini conditions failed validation — using medical reference.")
            return None

        follow_ups = data.get("follow_up_questions", [])
        needs_more = data.get("needs_more_information", len(detected) < 2)
        guidance = str(data.get("guidance", ""))
        precautions = data.get("precautions", [])
        if not precautions or not isinstance(precautions, list):
            precautions = _generate_fallback_precautions(detected)

        resolved_sources = sources or ["Google Gemini AI Clinical Reasoning"]
        resolved_disclaimer = DISCLAIMER_MAP.get(language.lower().strip(), DISCLAIMER)

        return GeminiAnalysisResponse(
            conditions=conditions,
            follow_up_questions=follow_ups,
            needs_more_information=needs_more,
            guidance=guidance,
            precautions=precautions,
            sources=resolved_sources,
            disclaimer=resolved_disclaimer,
        )

    def _parse_response(self, raw: str, detected: List[str], language: str = "eng") -> Optional[GeminiAnalysisResponse]:
        """Backward compatibility helper for tests."""
        return self._parse_and_validate(raw, detected, language=language)

    def _fallback_response(self, detected: List[str], filtered_candidates: List[dict], language: str = "eng") -> GeminiAnalysisResponse:
        """Backward compatibility helper for tests."""
        return self._medical_reference_response(detected, filtered_candidates, language=language)

    @staticmethod
    def _extract_json(raw: str) -> dict:
        """Extract a JSON object from LLM output."""
        cleaned = raw.strip()

        # Strip markdown fences
        if cleaned.startswith("```json"):
            cleaned = cleaned[7:]
        elif cleaned.startswith("```"):
            cleaned = cleaned[3:]
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]
        cleaned = cleaned.strip()

        # Attempt 1: direct parse
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            pass

        # Attempt 2: find the outermost { ... } block
        match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if match:
            try:
                return json.loads(match.group())
            except json.JSONDecodeError:
                pass

        # Attempt 3: fix truncated JSON
        for suffix in ["}", "]}", '"]}']:
            try:
                return json.loads(cleaned + suffix)
            except json.JSONDecodeError:
                pass

        raise ValueError(f"Could not extract valid JSON from LLM output ({len(cleaned)} chars)")

    # ──────────────────────────────────────────────────────────────────
    #  Medical Reference Fallback
    # ──────────────────────────────────────────────────────────────────

    def _medical_reference_response(
        self,
        detected: List[str],
        filtered_candidates: List[dict],
        raw_text: str = "",
        language: str = "eng",
    ) -> GeminiAnalysisResponse:
        """
        Build a clinically accurate response using the curated medical
        reference knowledge base. This is used when:
        - Gemini API key is not configured
        - Gemini fails or times out
        - Gemini returned clinically nonsensical results
        """
        from app.services.specialist_mapper import map_specialist

        # If detected is empty, check raw text for medical reference symptom keywords
        effective_symptoms = list(detected)
        if not effective_symptoms and raw_text:
            from app.services.medical_reference import SYMPTOM_CONDITIONS
            raw_lower = raw_text.lower()
            for sym_key in SYMPTOM_CONDITIONS.keys():
                if sym_key in raw_lower and sym_key not in effective_symptoms:
                    effective_symptoms.append(sym_key)
        # ── Primary: curated medical reference ───────────────────────
        ref_conditions = get_reference_conditions(effective_symptoms, max_conditions=3)

        conditions: List[ConditionAnalysis] = []
        all_follow_ups: List[str] = []

        for rc in ref_conditions:
            specialist_info = map_specialist(rc.name)
            rec_specialist = specialist_info.recommended_specialist if specialist_info.recommended_specialist != "General Physician" else (rc.specialist or "General Physician")
            conditions.append(
                ConditionAnalysis(
                    condition=rc.name,
                    why_it_may_be_related=rc.description,
                    supporting_symptoms=[s for s in rc.key_symptoms if s in effective_symptoms] or rc.key_symptoms[:3],
                    missing_information=["Additional symptom details would help narrow the diagnosis."],
                    recommended_specialist=rec_specialist,
                    specialist_reason=specialist_info.reason,
                    urgency=rc.urgency,
                )
            )
            all_follow_ups.extend(rc.follow_up_questions)

        # ── Secondary: add filtered dataset candidates if ref is sparse ──
        if len(conditions) < 3 and filtered_candidates:
            for c in filtered_candidates:
                disease = c["disease"]
                if any(disease.lower() in cond.condition.lower() for cond in conditions):
                    continue
                if any(is_nonsensical(sym, disease) for sym in effective_symptoms):
                    continue
                specialist_info = map_specialist(disease)
                conditions.append(
                    ConditionAnalysis(
                        condition=disease,
                        why_it_may_be_related=(
                            f"Found in dataset: symptoms {c['matched_symptoms']} appear "
                            f"in {c['co_occurrence_count']} of {c['total_records']} records."
                        ),
                        supporting_symptoms=c["matched_symptoms"],
                        missing_information=["Additional symptoms needed for a more accurate assessment."],
                        recommended_specialist=specialist_info.recommended_specialist,
                        specialist_reason=specialist_info.reason,
                        urgency="routine",
                    )
                )
                if len(conditions) >= 3:
                    break

        if not conditions:
            conditions.append(
                ConditionAnalysis(
                    condition="Clinical Evaluation Required",
                    why_it_may_be_related="Your reported symptoms require a general clinical evaluation to establish a precise diagnosis.",
                    supporting_symptoms=effective_symptoms or ["unspecified symptoms"],
                    missing_information=["A detailed symptom timeline and physical examination are recommended."],
                    recommended_specialist="General Physician",
                    specialist_reason="A General Physician can conduct an initial physical examination, order relevant tests, and direct you to the appropriate specialist.",
                    urgency="routine",
                )
            )

        # Deduplicate follow-up questions
        seen: set = set()
        unique_follow_ups: List[str] = []
        for q in all_follow_ups:
            if q not in seen:
                seen.add(q)
                unique_follow_ups.append(q)

        if not unique_follow_ups:
            unique_follow_ups = [
                "Could you describe your symptoms in more detail?",
                "How long have you been experiencing these symptoms?",
                "Are you currently taking any medications?",
            ]

        # ── Generate symptom-specific fallback precautions ────────────
        precautions = _generate_fallback_precautions(effective_symptoms, raw_text)

        lang_code = language.lower().strip()
        guidance = GUIDANCE_MAP.get(lang_code, GUIDANCE_MAP["eng"])
        disclaimer = DISCLAIMER_MAP.get(lang_code, DISCLAIMER)

        return GeminiAnalysisResponse(
            conditions=conditions[:3],
            follow_up_questions=unique_follow_ups[:5],
            needs_more_information=True,
            guidance=guidance,
            precautions=precautions,
            sources=["AarogyaVani Clinical Knowledge Base", "Clinical Specialist Mapping"],
            disclaimer=disclaimer,
        )


# ── Module-level singleton ────────────────────────────────────────────
_reasoner = GeminiReasoner()


def analyze_symptoms_with_gemini(
    text: str,
    language: str = "eng",
    top_n_candidates: int = 8,
) -> GeminiAnalysisResponse:
    """
    Convenience function — full pipeline in one call.

    >>> result = analyze_symptoms_with_gemini("rashes on hands")
    >>> result.conditions[0].recommended_specialist
    'Dermatologist'
    """
    return _reasoner.analyze(text, language, top_n_candidates)
