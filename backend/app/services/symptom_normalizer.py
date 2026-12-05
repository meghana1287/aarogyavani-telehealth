"""
Symptom Normalizer — maps natural-language text to canonical symptom names.

The 28 canonical symptom names come directly from the Healthcare CSV dataset.
No symptoms are invented.  Aliases provide multilingual and colloquial
coverage so that free-text like "swelling in joints" resolves to
["swelling", "joint pain"].
"""

import re
import logging
from typing import List, Tuple

logger = logging.getLogger(__name__)

# ── 28 canonical symptoms (exactly as in the Healthcare CSV) ──────────
CANONICAL_SYMPTOMS: List[str] = sorted([
    "abdominal pain", "anxiety", "appetite loss", "back pain",
    "blurred vision", "chest pain", "cough", "depression",
    "diarrhea", "dizziness", "fatigue", "fever",
    "headache", "insomnia", "joint pain", "muscle pain",
    "nausea", "rash", "runny nose", "shortness of breath",
    "sneezing", "sore throat", "sweating", "swelling",
    "tremors", "vomiting", "weight gain", "weight loss",
])

# ── Alias map: alias → canonical symptom name ─────────────────────────
# Includes English variants, common misspellings, plural forms,
# Telugu (te) and Hindi (hi) terms.
# Sorted longest-first at runtime so "shortness of breath" matches
# before "breath".
SYMPTOM_ALIASES: dict[str, List[str]] = {
    "abdominal pain": [
        "abdominal pain", "stomach ache", "stomach pain", "tummy ache",
        "tummy pain", "belly pain", "belly ache", "abdomen pain",
        "cramps in stomach", "stomach cramps", "abdominal cramps",
        "acid reflux", "acidity", "heartburn", "indigestion", "gas trouble",
        "burning sensation in chest", "burning sensation in stomach",
        "gastric pain", "gerd",
        "పొట్ట నొప్పి", "కడుపు నొప్పి", "ఎసిడిటీ", "గ్యాస్",
        "पेट दर्द", "पेट में दर्द", "पेट में ऐंठन", "एसिडिटी", "सीने में जलन", "गैस",
        "पोटदुखी", "पोटात दुखणे", "पोटात वेदना", "पोटात कळ", "अ‍ॅसिडीटी", "गॅस", "छातीत जळजळ", "अपचन", "पोटात जळजळ",
        "ಹೊಟ್ಟೆ ನೋವು", "ಹೊಟ್ಟೆನೋವು", "ಹೊಟ್ಟೆಯಲ್ಲಿ ನೋವು", "ಅಸಿಡಿಟಿ", "ಗ್ಯಾಸ್ಟ್ರಿಕ್", "ಎದೆಯುರಿ", "ಅಜೀರ್ಣ",
    ],
    "anxiety": [
        "anxiety", "anxious", "nervousness", "nervous", "worried",
        "panic", "panic attack", "restless", "restlessness", "uneasy",
        "ఆందోళన", "చింత",
        "चिंता", "घबराहट", "बेचैनी",
        "घबराट", "अस्वस्थता", "भीती वाटणे", "तणाव",
        "ಆತಂಕ", "ಹೆದರಿಕೆ", "ಗಾಬರಿ", "ಅಶಾಂತಿ",
    ],
    "appetite loss": [
        "appetite loss", "loss of appetite", "no appetite",
        "not hungry", "poor appetite", "reduced appetite",
        "don't feel like eating", "cant eat", "can't eat",
        "ఆకలి లేకపోవడం", "ఆకలి తగ్గడం",
        "भूख न लगना", "भूख कम",
        "भूक न लागणे", "भूक मंदावणे", "भूक कमी होणे", "जेवण न जाणे",
        "ಹಸಿವಾಗದಿರುವುದು", "ಹಸಿವು ನಷ್ಟ", "ಹಸಿವು ಕಡಿಮೆಯಾಗುವುದು", "ಊಟ ಸೇರದಿರುವುದು",
    ],
    "back pain": [
        "back pain", "backache", "back ache", "lower back pain",
        "upper back pain", "spine pain", "lumbar pain",
        "నడుము నొప్పి", "వెన్ను నొప్పి",
        "कमर दर्द", "पीठ दर्द", "पीठ में दर्द",
        "पाठदुखी", "कंबरदुखी", "पाठीत दुखणे", "कंबरेत वेदना", "पाठीचा कणा दुखणे",
        "ಬೆನ್ನು ನೋವು", "ಬೆನ್ನುನೋವು", "ಸೊಂಟ ನೋವು", "ಸೊಂಟನೋವು",
    ],
    "blurred vision": [
        "blurred vision", "blurry vision", "blurry eyes",
        "vision blurred", "can't see clearly", "foggy vision",
        "hazy vision", "double vision",
        "మసకబారిన దృష్టి",
        "धुंधली दृष्टि", "धुंधला दिखना", "नज़र धुंधली",
        "अस्पष्ट दृष्टी", "धूसर दिसणे", "डोळ्यांसमोर अंधारी", "कमी दिसणे", "धुरकट दिसणे",
        "ಮಸುಕಾದ ದೃಷ್ಟಿ", "ಕಣ್ಣು ಮಸುಕು", "ಮಬ್ಬಾಗಿ ಕಾಣುವುದು", "ಕಣ್ಣು ಸರಿಯಾಗಿ ಕಾಣದಿರುವುದು",
    ],
    "chest pain": [
        "chest pain", "chest tightness", "tight chest",
        "pain in chest", "chest discomfort", "chest pressure",
        "ఛాతీ నొప్పి", "ఛాతీలో నొప్పి",
        "सीने में दर्द", "छाती में दर्द", "छाती दर्द",
        "छातीत दुखणे", "छातीत वेदना", "छातीत तीव्र वेदना", "छातीत तीव्र दुखणे", "छाती दुखणे", "छाती दाटून येणे", "छातीवर दाब", "छातीत भरून येणे",
        "ಎದೆ ನೋವು", "ಎದೆನೋವು", "ತೀವ್ರ ಎದೆ ನೋವು", "ಎದೆಯಲ್ಲಿ ನೋವು", "ಎದೆಯಲ್ಲಿ ತೀವ್ರ ನೋವು", "ಎದೆಯಲ್ಲಿ ಭಾರ", "ಎದೆ ಬಿಗಿತ",
    ],
    "cough": [
        "cough", "coughing", "dry cough", "wet cough",
        "persistent cough", "chronic cough", "hacking cough",
        "దగ్గు",
        "खांसी", "खाँसी", "सूखी खांसी",
        "खोकला", "खोकणे", "कोरडा खोकला", "कफ", "कफाचा खोकला",
        "ಕೆಮ್ಮು", "ಒಣ ಕೆಮ್ಮು", "ಕಫ", "ನೆಗಡಿ ಕೆಮ್ಮು",
    ],
    "depression": [
        "depression", "depressed", "feeling sad", "sadness",
        "feeling low", "hopelessness", "hopeless", "low mood",
        "నిరాశ", "విచారం",
        "अवसाद", "उदासी", "मन उदास",
        "उदासीनता", "नैराश्य", "मन खिन्न होणे", "उदास वाटणे",
        "ಖಿನ್ನತೆ", "ನಿರಾಶೆ", "ಮನೋವೇದನೆ", "ಬೇಸರ",
    ],
    "diarrhea": [
        "diarrhea", "diarrhoea", "loose stools", "loose motions",
        "watery stools", "frequent stools", "runs", "the runs",
        "విరేచనాలు", "అతిసారం",
        "दस्त", "पतले दस्त", "लूज मोशन",
        "जुलाब", "अतिसार", "पातळ शौचास होणे", "संडास लागणे", "लूज मोशन",
        "ಭೇದಿ", "ಅತಿಸಾರ", "ಹೊಟ್ಟೆ ತೊಳೆಸುವುದು", "ಲೂಸ್ ಮೋಷನ್", "ನೀರು ಭೇದಿ",
    ],
    "dizziness": [
        "dizziness", "dizzy", "lightheaded", "light headed",
        "light-headed", "vertigo", "giddiness", "giddy",
        "room spinning", "head spinning", "spinning",
        "తల తిరగడం",
        "चक्कर", "चक्कर आना", "सिर घूमना",
        "चक्कर येणे", "गरगरणे", "डोके फिरणे", "अंधारी येणे", "भोवळ येणे",
        "ತಲೆಸುತ್ತು", "ತಲೆ ತಿರುಗುವುದು", "ಕಣ್ಣು ಕತ್ತಲೆ ಬರುವುದು",
    ],
    "fatigue": [
        "fatigue", "tired", "tiredness", "exhaustion", "exhausted",
        "lethargy", "lethargic", "weakness", "weak", "no energy",
        "lack of energy", "feeling drained", "malaise",
        "అలసట", "బలహీనత",
        "थकान", "थकावट", "कमज़ोरी", "कमजोरी",
        "थकवा", "थकल्यासारखे वाटणे", "अशक्तपणा", "त्राण नसणे", "गळल्यासारखे वाटणे",
        "ಆಯಾಸ", "ದಣಿವು", "ದೌರ್ಬಲ್ಯ", "ಸುಸ್ತು", "ಬಲಹೀನತೆ",
    ],
    "fever": [
        "fever", "feverish", "high temperature", "temperature",
        "pyrexia", "hot body", "mild fever", "high fever",
        "chills and fever", "febrile", "chills", "cold chills",
        "జ్వరం", "జ్వరము", "జ్వర", "చలి",
        "बुखार", "तेज बुखार", "हल्का बुखार", "ज्वर", "ठंड लगना", "कंपकंपी",
        "ताप", "अंगात ताप", "कणकण", "ताप येणे", "थंडी वाजून ताप", "तापमानात वाढ", "थंडी वाजणे",
        "ಜ್ವರ", "ಮೈ ಬಿಸಿ", "ಚಳಿ ಜ್ವರ", "ತೀವ್ರ ಜ್ವರ", "ಚಳಿ",
    ],
    "headache": [
        "headache", "head ache", "head pain", "pain in head",
        "severe headache", "throbbing head", "migraine headache",
        "splitting headache", "tension headache", "sinus headache",
        "head is aching", "head aching", "aching head",
        "తలనొప్పి",
        "सिरदर्द", "सिर दर्द", "सिर में दर्द",
        "डोकेदुखी", "डोके दुखणे", "माथा दुखणे", "अर्धशिशी", "मायग्रेन",
        "ತಲೆನೋವು", "ತಲೆ ನೋವು", "ತಲೆ ಭಾರ", "ಮೈಗ್ರೇನ್",
    ],
    "insomnia": [
        "insomnia", "sleeplessness", "can't sleep", "cant sleep",
        "unable to sleep", "difficulty sleeping", "sleep problems",
        "sleep trouble", "disturbed sleep",
        "నిద్ర లేమి", "నిద్ర రాకపోవడం",
        "अनिद्रा", "नींद न आना", "नींद नहीं आती",
        "निद्रानाश", "झोप न येणे", "झोप न लागणे", "अस्वस्थ झोप",
        "ನಿದ್ರಾಹೀನತೆ", "ನಿದ್ದೆ ಬಾರದಿರುವುದು", "ನಿದ್ರೆಯ ಕೊರತೆ",
    ],
    "joint pain": [
        "joint pain", "joint ache", "aching joints", "painful joints",
        "knee pain", "hip pain", "wrist pain", "elbow pain",
        "pain in joints", "joints hurt", "joint stiffness",
        "stiff joints", "swollen joints", "swelling in joints",
        "joints swelling", "arthralgia",
        "కీళ్ళ నొప్పి", "కీళ్ల నొప్పి",
        "जोड़ों में दर्द", "जोड़ दर्द", "घुटनों में दर्द",
        "सांधेदुखी", "सांधे दुखणे", "गुडघेदुखी", "गुडघे दुखणे", "सांध्यांमध्ये वेदना", "सांधे सुजणे",
        "ಕೀಲು ನೋವು", "ಕೀಲುನೋವು", "ಮಂಡಿ ನೋವು", "ಕೀಲುಗಳಲ್ಲಿ ನೋವು", "ಕೀಲು ಊತ",
    ],
    "muscle pain": [
        "muscle pain", "muscle ache", "myalgia", "body ache",
        "body pain", "sore muscles", "muscle soreness",
        "muscle cramps", "muscles hurt", "aching muscles",
        "కండరాల నొప్పి",
        "मांसपेशियों में दर्द", "बदन दर्द", "शरीर दर्द",
        "स्नायूदुखी", "अंगदुखी", "स्नायू दुखणे", "अंग दुखणे", "शरीर दुखणे",
        "ಸ್ನಾಯು ನೋವು", "ಮೈಕೈ ನೋವು", "ಸ್ನಾಯು ಸೆಳೆತ", "ದೇಹದ ನೋವು",
    ],
    "nausea": [
        "nausea", "nauseous", "feeling sick", "queasy",
        "queasiness", "feel like vomiting", "urge to vomit",
        "వికారం",
        "मतली", "जी मिचलाना", "उबकाई",
        "मळमळ", "मळमळणे", "उलटी आल्यासारखे वाटणे", "जीव घाबरणे",
        "ವಾಕರಿಕೆ", "ವಾಂತಿ ಬಂದಂತಾಗುವುದು", "ಹೊಟ್ಟೆ ತೊಳಸುವುದು",
    ],
    "rash": [
        "rash", "rashes", "skin rash", "skin rashes",
        "red spots", "spots on skin", "skin irritation",
        "rashes on hands", "rashes on body", "red patches",
        "hives", "skin eruption", "breakout",
        "దద్దుర్లు", "చర్మ దద్దుర్లు",
        "चकत्ते", "दाने", "त्वचा पर दाने", "रैश",
        "पुरळ", "अंगावर पुरळ", "पित्त", "खाज सुटणे", "लाल चट्टे", "त्वचेवर पुरळ",
        "ದದ್ದು", "ದದ್ದುಗಳು", "ಚರ್ಮದ ದದ್ದು", "ತುರಿಕೆ", "ಕೆಂಪು ಕಲೆಗಳು", "ಅಲರ್ಜಿ ಗುಳ್ಳೆಗಳು",
    ],
    "runny nose": [
        "runny nose", "running nose", "nasal discharge",
        "nasal drip", "stuffy nose", "blocked nose",
        "congestion", "nasal congestion", "nose running",
        "cold", "colds", "common cold", "head cold", "caught a cold", "catch a cold",
        "having a cold", "severe cold", "cold and cough", "cold symptoms", "flu and cold",
        "rhinitis", "coryza",
        "ముక్కు కారడం", "జలుబు",
        "नाक बहना", "बंद नाक", "सर्दी", "जुकाम", "नजला",
        "नाक वाहणे", "वाहणारे नाक", "सर्दी", "नाक गळणे", "नाक बंद", "पडसे",
        "ನೆಗಡಿ", "ಮೂಗು ಸೋರುವುದು", "ಮೂಗು ಕಟ್ಟುವುದು", "ಶೀತ",
    ],
    "shortness of breath": [
        "shortness of breath", "breathless", "breathlessness",
        "difficulty breathing", "hard to breathe", "can't breathe",
        "cant breathe", "breathing difficulty", "breathing problems",
        "labored breathing", "laboured breathing", "dyspnea",
        "ఊపిరి ఆడకపోవడం", "ఊపిరి అందకపోవడం",
        "सांस फूलना", "सांस लेने में तकलीफ", "सांस की तकलीफ",
        "श्वास घेण्यास त्रास", "श्वास घेता येत नाही", "श्वास घेता न येणे", "दम लागणे", "श्वास कोंडणे", "श्वास अपुरा पडणे", "धाप लागणे", "श्वास गुदमरणे",
        "ಉಸಿರಾಟದ ತೊಂದರೆ", "ಉಸಿರಾಡಲು ಕಷ್ಟ", "ಉಸಿರು ಕಟ್ಟುವಿಕೆ", "ಉಸಿರು ಬಿಗಿಹಿಡಿಯುವುದು", "ಉಸಿರು ಬರುತ್ತಿಲ್ಲ", "ಉಸಿರಾಡಲು ಆಗುತ್ತಿಲ್ಲ", "ದಮ್ಮು",
    ],
    "sneezing": [
        "sneezing", "sneeze", "sneezes", "continuous sneezing",
        "frequent sneezing",
        "తుమ్ములు",
        "छींक", "छींकना", "बार-बार छींक",
        "शिंका", "शिंका येणे", "सतत शिंका", "शिंकणे",
        "ಸೀನುವಿಕೆ", "ಸೀನು", "ಸೀನುವುದು", "ನಿರಂತರ ಸೀನು",
    ],
    "sore throat": [
        "sore throat", "throat pain", "throat ache",
        "painful throat", "scratchy throat", "throat irritation",
        "swollen throat", "burning throat", "strep throat",
        "గొంతు నొప్పి",
        "गले में दर्द", "गला दर्द", "गले में खराश",
        "घसा दुखणे", "घशात खवखव", "घशात वेदना", "घसा बसणे", "घशात सूज",
        "ಗಂಟಲು ನೋವು", "ಗಂಟಲು ಕೆರೆತ", "ಗಂಟಲಿನಲ್ಲಿ ನೋವು", "ಗಂಟಲು ಊತ",
    ],
    "sweating": [
        "sweating", "excessive sweating", "night sweats",
        "profuse sweating", "perspiration", "cold sweats",
        "చెమట",
        "पसीना", "अत्यधिक पसीना", "रात को पसीना",
        "घाम येणे", "खूप घाम", "रात्री घाम येणे", "घामट वाटणे",
        "ಬೆವರು", "ಅತಿಯಾದ ಬೆವರು", "ರಾತ್ರಿ ಬೆವರುವುದು",
    ],
    "swelling": [
        "swelling", "swollen", "edema", "oedema",
        "puffy", "puffiness", "inflammation", "fluid buildup",
        "bloating", "bloated",
        "వాపు",
        "सूजन", "फूलना",
        "सूज", "सुजणे", "अंगावर सूज", "पायावर सूज", "सूज येणे",
        "ಊತ", "ಊದಿಕೊಳ್ಳುವುದು", "ದೇಹದ ಊತ", "ಕಾಲು ಊತ",
    ],
    "tremors": [
        "tremors", "tremor", "shaking", "shaky", "shivering",
        "trembling", "involuntary shaking", "hand tremors",
        "వణుకు",
        "कंपन", "कांपना", "हाथ कांपना",
        "थरथरणे", "हात थरथरणे", "कंपन", "थरथर कापणे", "कापणे",
        "ನಡುಕ", "ಕೈ ನಡುಕ", "ದೇಹ ನಡುಗುವುದು",
    ],
    "vomiting": [
        "vomiting", "vomit", "throwing up", "puking", "puke",
        "emesis", "being sick",
        "వాంతులు",
        "उल्टी", "उलटी", "कै",
        "उलटी", "उलट्या", "उलटी होणे", "ओकारी",
        "ವಾಂತಿ", "ವಾಂತಿ ಮಾಡುವುದು", "ವಾಂತಿಗಳು",
    ],
    "weight gain": [
        "weight gain", "gaining weight", "putting on weight",
        "increased weight", "getting heavier", "obesity",
        "బరువు పెరగడం",
        "वज़न बढ़ना", "वजन बढ़ना", "मोटापा",
        "वजन वाढणे", "वजनात वाढ", "लठ्ठपणा",
        "ತೂಕ ಹೆಚ್ಚಾಗುವುದು", "ತೂಕ ಹೆಚ್ಚಳ", "ದಪ್ಪಗಾಗುವುದು",
    ],
    "weight loss": [
        "weight loss", "losing weight", "lost weight",
        "unintentional weight loss", "unexplained weight loss",
        "getting thinner",
        "బరువు తగ్గడం",
        "वज़न कम होना", "वजन घटना", "वजन कम",
        "वजन कमी होणे", "वजन घटणे", "कृश होणे",
        "ತೂಕ ಕಡಿಮೆಯಾಗುವುದು", "ತೂಕ ಇಳಿಕೆ", "ತೂಕ ನಷ್ಟ",
    ],
}

# ── Precomputed: (alias_lower, canonical) pairs sorted longest-first ──
_ALIAS_PAIRS: List[Tuple[str, str]] = []
for canonical, aliases in SYMPTOM_ALIASES.items():
    for alias in aliases:
        _ALIAS_PAIRS.append((alias.lower(), canonical))
_ALIAS_PAIRS.sort(key=lambda pair: -len(pair[0]))

# Precompile word-boundary patterns for each alias
_ALIAS_PATTERNS: List[Tuple[re.Pattern, str]] = []
for alias_lower, canonical in _ALIAS_PAIRS:
    try:
        pattern = re.compile(r"(?<!\w)" + re.escape(alias_lower) + r"(?!\w)")
        _ALIAS_PATTERNS.append((pattern, canonical))
    except re.error:
        pass


def normalize_symptoms(text: str) -> List[str]:
    """
    Extract canonical symptom names from free-form natural language text.

    Supports:
      - English, Telugu, Hindi
      - Colloquial/plural forms ("rashes on hands" → "rash")
      - Multi-symptom input ("fever and cough" → ["cough", "fever"])
      - Partial phrases ("swelling in joints" → ["joint pain", "swelling"])

    Returns a sorted, deduplicated list of canonical symptom names.
    """
    if not text or not text.strip():
        return []

    text_lower = text.lower().strip()
    found: set[str] = set()

    # Pass 1: Alias-based matching (longest-first to avoid partial overlaps)
    remaining = text_lower
    for pattern, canonical in _ALIAS_PATTERNS:
        if pattern.search(remaining):
            found.add(canonical)
            # Blank out matched region to prevent double-counting
            remaining = pattern.sub(" ", remaining)

    # Pass 2: Direct canonical name scan on original text
    for sym in CANONICAL_SYMPTOMS:
        if sym not in found:
            pat = re.compile(r"(?<!\w)" + re.escape(sym) + r"(?!\w)")
            if pat.search(text_lower):
                found.add(sym)

    # Pass 2.5: Substring matching for Indic (Telugu/Hindi/Marathi/Kannada) aliases
    # Word-boundary regex \b doesn't work reliably for Indic scripts where
    # conjugated forms share a root or contain combining diacritics/matras.
    # Use substring containment for non-ASCII aliases across the entire text.
    for alias_lower, canonical in _ALIAS_PAIRS:
        if canonical in found:
            continue
        # Only apply substring matching for non-ASCII (Indic) aliases
        if any(ord(c) > 127 for c in alias_lower):
            if alias_lower in text_lower:
                found.add(canonical)

    if found:
        return sorted(found)

    # Pass 3: If regex found nothing, try AI Provider only if real Gemini is available
    try:
        from app.services.ai_provider import GeminiProvider
        from app.core.config import settings
        import os
        api_key = (
            getattr(settings, "GEMINI_API_KEY", "") or
            getattr(settings, "LLM_API_KEY", "") or
            os.environ.get("GEMINI_API_KEY", "") or
            os.environ.get("GOOGLE_API_KEY", "") or ""
        )
        if api_key and api_key != "your-google-gemini-api-key-here" and len(api_key) > 10:
            provider = GeminiProvider(api_key=api_key)
            if provider.is_available():
                prompt = (
                    f"Match the patient's text to one or more of these symptoms: {CANONICAL_SYMPTOMS}\n"
                    f"Patient text: \"{text}\"\n"
                    f"Return ONLY the exact matched symptom names separated by commas. If no close match, return 'none'."
                )
                response_text = provider.generate_response(
                    system_instruction="You extract canonical medical symptoms accurately.",
                    history=[],
                    new_message=prompt,
                )
                if response_text and "none" not in response_text.lower():
                    words = [w.strip().lower() for w in response_text.split(",")]
                    ai_found = {w for w in words if w in CANONICAL_SYMPTOMS}
                    if ai_found:
                        return sorted(ai_found)
    except Exception as e:
        logger.debug(f"Gemini symptom extraction skipped: {e}")

    return []
