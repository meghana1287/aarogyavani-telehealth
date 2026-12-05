import os
import re

file_path = "app/services/ml_service.py"
with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

old_func = """    def _translate_response(self, condition: str, specialist: str, guidance: str, language: str) -> Tuple[str, str, str]:
        if not language or language.lower() in ["eng", "en"]:
            return condition, specialist, guidance
        try:
            from app.services.ai_provider import get_ai_provider
            ai = get_ai_provider()
            lang_name = "Telugu" if "te" in language.lower() else "Hindi" if "hi" in language.lower() else language
            prompt = f"Translate the following into {lang_name}. Output exactly 3 lines:\\n1. {condition}\\n2. {specialist}\\n3. {guidance}"
            res = ai.generate_response(f"You are a medical translator. Output EXACTLY 3 lines translated to {lang_name}, no prefixes.", [], prompt)
            lines = [line.strip().lstrip("123.- ") for line in res.strip().split("\\n") if line.strip()]
            if len(lines) >= 3:
                return lines[0], lines[1], " ".join(lines[2:])
            return condition, specialist, guidance
        except Exception as e:
            logger.error(f"Response translation failed: {e}")
            return condition, specialist, guidance"""

new_func = """    def _translate_response(self, condition: str, specialist: str, guidance: str, language: str) -> Tuple[str, str, str]:
        if not language or language.lower() in ["eng", "en"]:
            return condition, specialist, guidance
        
        # Fast Dictionary Lookup
        from app.services.ml_translations import TELUGU_DISEASES, TELUGU_SPECIALISTS, HINDI_DISEASES, HINDI_SPECIALISTS
        
        lang_lower = language.lower()
        if "te" in lang_lower:
            t_cond = TELUGU_DISEASES.get(condition, condition)
            t_spec = TELUGU_SPECIALISTS.get(specialist, specialist)
            t_guid = f"మీరు తెలిపిన లక్షణాల ప్రకారం ({t_cond}) అవకాశం ఉన్నట్లు మోడల్ సూచిస్తుంది. దయచేసి {t_spec} ని సంప్రదించండి."
            return t_cond, t_spec, t_guid
        elif "hi" in lang_lower:
            h_cond = HINDI_DISEASES.get(condition, condition)
            h_spec = HINDI_SPECIALISTS.get(specialist, specialist)
            h_guid = f"आपके बताए गए लक्षणों के आधार पर मॉडल ने ({h_cond}) की संभावना दर्शाई है। कृपया {h_spec} से परामर्श लें।"
            return h_cond, h_spec, h_guid

        try:
            from app.services.ai_provider import get_ai_provider
            ai = get_ai_provider()
            prompt = f"Translate the following into {language}. Output exactly 3 lines:\\n1. {condition}\\n2. {specialist}\\n3. {guidance}"
            res = ai.generate_response(f"You are a medical translator. Output EXACTLY 3 lines translated to {language}, no prefixes.", [], prompt)
            lines = [line.strip().lstrip("123.- ") for line in res.strip().split("\\n") if line.strip()]
            if len(lines) >= 3:
                return lines[0], lines[1], " ".join(lines[2:])
            return condition, specialist, guidance
        except Exception as e:
            logger.error(f"Response translation failed: {e}")
            return condition, specialist, guidance"""

content = content.replace(old_func, new_func)

with open(file_path, "w", encoding="utf-8") as f:
    f.write(content)

print("Enhanced translation logic in ml_service.py")
