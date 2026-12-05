import logging
from typing import Dict, Optional, Tuple

logger = logging.getLogger(__name__)

# Documented Warning Sign Categories (Deterministic Ruleset)
# These represent strict keyword-matching sets independent of any ML or LLM logic.
EMERGENCY_RULES = {
    "Cardiovascular": {
        "en": ["chest pain", "heart attack", "crushing pain", "chest pressure", "cardiac arrest"],
        "te": ["గుండె నొప్పి", "గుండెపోటు", "ఛాతీలో నొప్పి", "ఛాతీలో భారం"],
        "hi": ["छाती में दर्द", "हार्ट अटैक", "दिल का दौरा", "सीने में दर्द", "सीने में भारीपन"],
        "mr": ["छातीत दुखणे", "हार्ट अटॅक", "हृदयविकाराचा झटका", "छातीत तीव्र वेदना", "छातीवर दाब"],
        "kn": ["ಎದೆ ನೋವು", "ಹೃದಯಾಘಾತ", "ಹಾರ್ಟ್ ಅಟ್ಯಾಕ್", "ಎದೆಯಲ್ಲಿ ಭಾರ", "ತೀವ್ರ ಎದೆ ನೋವು"]
    },
    "Respiratory": {
        "en": ["can't breathe", "breathless", "choking", "gasping", "shortness of breath", "not breathing"],
        "te": ["శ్వాస", "ఊపిరి ఆడటం లేదు", "ఊపిరి అందడం లేదు", "ఉక్కిరిబిక్కిరి"],
        "hi": ["सांस", "सांस लेने में तकलीफ", "सांस नहीं आ रही", "दम घुटना"],
        "mr": ["श्वास घेता येत नाही", "श्वास घेण्यास त्रास", "दम लागणे", "श्वास कोंडणे", "धाप लागणे"],
        "kn": ["ಉಸಿರಾಡಲು ಕಷ್ಟ", "ಉಸಿರು ಕಟ್ಟುವಿಕೆ", "ಉಸಿರಾಟದ ತೊಂದರೆ", "ಉಸಿರು ಬರುತ್ತಿಲ್ಲ"]
    },
    "Neurological": {
        "en": ["stroke", "faint", "unconscious", "paralyzed", "can't move", "seizure", "slurred speech"],
        "te": ["స్పృహ", "పక్షవాతం", "మూర్ఛ", "కదలలేకపోతున్నాను"],
        "hi": ["बेहोश", "लकवा", "दौरा", "चक्कर खाकर", "बोलने में दिक्कत"],
        "mr": ["पक्षाघात", "स्ट्रोक", "बेशुद्ध", "चक्कर येऊन पडणे", "झटका", "बोलता न येणे"],
        "kn": ["ಪಾರ್ಶ್ವವಾಯು", "ಸ್ಟ್ರೋಕ್", "ಪ್ರಜ್ಞಾಹೀನ", "ಮೂರ್ಛೆ", "ಫಿಟ್ಸ್", "ಮಾತನಾಡಲು ಕಷ್ಟ"]
    },
    "Trauma_and_Psychiatric": {
        "en": ["bleeding heavily", "suicide", "kill myself", "poison", "overdose", "severe injury"],
        "te": ["రక్తస్రావం", "ఆత్మహత్య", "విషం", "తీవ్రమైన గాయం"],
        "hi": ["खून बह रहा है", "आत्महत्या", "ज़हर", "गंभीर चोट"],
        "mr": ["खूप रक्तस्त्राव", "आत्महत्या", "विष", "गंभीर दुखापत"],
        "kn": ["ತೀವ್ರ ರಕ್ತಸ್ರಾವ", "ಆತ್ಮಹತ್ಯೆ", "ವಿಷ", "ತೀವ್ರ ಗಾಯ"]
    }
}

# Predefined clear, translated guidance strings.
# Must avoid false reassurance and explicitly instruct seeking local emergency care.
GUIDANCE_MESSAGES = {
    "en": "CRITICAL ALERT: Your input suggests a potential medical emergency. Please stop using this app and dial local emergency services (108 or 112) or visit the nearest hospital immediately.",
    "te": "క్లిష్టమైన హెచ్చరిక: మీరు చెప్పిన లక్షణాలు అత్యవసర వైద్య పరిస్థితిని సూచిస్తున్నాయి. దయచేసి వెంటనే 108 కు కాల్ చేయండి లేదా సమీపంలోని ఆసుపత్రికి వెళ్లండి.",
    "hi": "गंभीर चेतावनी: आपके लक्षण संभावित चिकित्सा आपातकाल (इमरजेंसी) का संकेत देते हैं। कृपया तुरंत 108 पर कॉल करें या नजदीकी अस्पताल जाएं।",
    "mr": "गंभीर चेतावणी: तुमची लक्षणे संभाव्य वैद्यकीय आणीबाणी दर्शवतात. कृपया हे ॲप वापरणे थांबवा आणि ताबडतोब आपत्कालीन सेवांना (१०८ किंवा ११२) कॉल करा किंवा जवळच्या रुग्णालयात जा.",
    "kn": "ತುರ್ತು ಎಚ್ಚರಿಕೆ: ನಿಮ್ಮ ರೋಗಲಕ್ಷಣಗಳು ಸಂಭಾವ್ಯ ವೈದ್ಯಕೀಯ ತುರ್ತು ಪರಿಸ್ಥಿತಿಯನ್ನು ಸೂಚಿಸುತ್ತವೆ. ದಯವಿಟ್ಟು ತಕ್ಷಣವೇ ಸ್ಥಳೀಯ ತುರ್ತು ಸೇವೆಗಳಿಗೆ (108 ಅಥವಾ 112) ಕರೆ ಮಾಡಿ ಅಥವಾ ಹತ್ತಿರದ ಆಸ್ಪತ್ರೆಗೆ ಭೇಟಿ ನೀಡಿ."
}

class EmergencyScreener:
    """
    Independent, deterministic emergency screening layer.
    Operates strictly on keyword extraction. Does NOT diagnose.
    """
    
    @staticmethod
    def _normalize_lang(language: str) -> str:
        lang_lower = language.lower()
        if lang_lower in ["te", "tel", "telugu", "te-in"]:
            return "te"
        if lang_lower in ["hi", "hin", "hindi", "hi-in"]:
            return "hi"
        if lang_lower in ["mr", "mar", "marathi", "mr-in"]:
            return "mr"
        if lang_lower in ["kn", "kan", "kannada", "kn-in"]:
            return "kn"
        return "en" # Fallback to English

    @classmethod
    def screen(cls, text: str, language: str) -> Tuple[bool, Optional[str], Optional[str]]:
        """
        Screens the text for emergency keywords.
        Returns: (is_emergency: bool, matched_category: str, guidance: str)
        """
        if not text:
            return False, None, None

        normalized_lang = cls._normalize_lang(language)
        text_lower = text.lower()

        # Iterate over all categories to check for trigger words
        for category, lang_dict in EMERGENCY_RULES.items():
            # Check the specific language first
            keywords = lang_dict.get(normalized_lang, [])
            for kw in keywords:
                if kw in text_lower:
                    guidance = GUIDANCE_MESSAGES.get(normalized_lang, GUIDANCE_MESSAGES["en"])
                    return True, category, guidance
            
            # Cross-lingual check (in case of mixed input like English symptoms in Telugu UI)
            if normalized_lang != "en":
                for kw in lang_dict.get("en", []):
                    if kw in text_lower:
                        # We detected English keywords in a non-English session.
                        # Still output guidance in the requested UI language.
                        guidance = GUIDANCE_MESSAGES.get(normalized_lang, GUIDANCE_MESSAGES["en"])
                        return True, category, guidance

        return False, None, None
