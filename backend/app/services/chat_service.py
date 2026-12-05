"""
Chat Service — AI Health Conversation with Integrated Symptom Analysis

Architecture:
    User message
        ↓
    Emergency screen (fast path)
        ↓
    Health/Symptom detection (broad NLP — catches any health condition)
        ↓  YES
        ├── Run symptom analysis pipeline (Gemini + medical reference)
        ├── Generate conversational response (Gemini) that:
        │     • Acknowledges the condition empathetically
        │     • Gives preliminary precautions
        │     • Recommends specialist
        │     • Asks 1 targeted follow-up question
        └── Return: { reply, action: "analysis_available", analysis_data }
        ↓  NO
    General health Q&A (Gemini for health questions)
        ↓
    Return: { reply }
"""

import logging
import re
import os
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
from app.models.chat import ChatSession, ChatMessage
from app.services.emergency_screener import EmergencyScreener

logger = logging.getLogger(__name__)

# ── Language helpers ─────────────────────────────────────────────────────────

def resolve_language_info(lang: str) -> tuple:
    l = lang.lower().strip()
    if l in ["tel", "te", "te-in", "telugu"]:
        return "Telugu", "te-IN", "tel"
    elif l in ["hin", "hi", "hi-in", "hindi"]:
        return "Hindi", "hi-IN", "hin"
    elif l in ["mar", "mr", "mr-in", "marathi"]:
        return "Marathi", "mr-IN", "mar"
    elif l in ["kan", "kn", "kn-in", "kannada"]:
        return "Kannada", "kn-IN", "kan"
    else:
        return "English", "en-IN", "eng"


# ── Health condition detection — broad & flexible ─────────────────────────────
# Catches ANY health situation described in natural language:
# injuries, bites, burns, eye/ear problems, emotional distress, etc.

_HEALTH_TRIGGERS = [
    # First-person symptom statements
    r"\b(i have|i am having|i feel|i am feeling|i'm feeling|i've been|i got|i got a|i've got)\b",
    r"\b(suffering from|experiencing|noticed|developed|dealing with|struggling with)\b",
    r"\b(my .{0,30}(hurts?|aches?|is sore|is swollen|is red|is burning|is itching|is painful|is bleeding|is numb|is tingling|is infected|is inflamed))\b",
    # Common symptoms
    r"\b(pain|ache|aching|hurt|hurting|sore|swollen|swelling|fever|cough|rash|rashes|itch|itchy|bleed|bleeding)\b",
    r"\b(headache|nausea|vomit|vomiting|dizziness|dizzy|fatigue|tired|weakness|breathless|wheezing|shortness)\b",
    r"\b(cold|flu|infection|allergy|allergic|inflammation|wound|injury|cut|bruise|burn|sprain|fracture|bite|sting|redness)\b",
    # Body parts with issues
    r"\b(joint|skin|chest|stomach|abdomen|eye|ear|throat|back|leg|arm|hand|foot|head|neck|shoulder|knee|ankle|wrist)\b.*\b(pain|ache|hurt|sore|swollen|red|bleed|itch|numb|burn|infected)\b",
    # Injury / trauma
    r"\b(bitten|bit|stung|burned|burnt|cut|fell|fallen|twisted|sprained|fractured|broke|broken|hit|injured|accident|wound)\b",
    # Systemic / general
    r"\b(not feeling well|feel sick|feeling unwell|unwell|under the weather|not feeling good|feeling bad)\b",
    r"\b(insomnia|can't sleep|trouble sleeping|no appetite|weight loss|night sweats|chills|shivering|dehydrated)\b",
    r"\b(pus|discharge|smelly|foul|swollen glands|lymph|lump|bump|growth|abscess|boil)\b",
    # Eye/ear specific
    r"\b(blurry vision|blurred vision|eye pain|eye redness|eye discharge|ear pain|ear ache|ringing in ear|tinnitus)\b",
    r"\b(hearing loss|loss of hearing|can't hear|vision loss|can't see|double vision)\b",
    # Digestive
    r"\b(diarrhea|constipation|bloating|gas|acidity|heartburn|acid reflux|stomach pain|abdominal pain)\b",
    # Mental/emotional — still health
    r"\b(anxiety|anxious|panic|depressed|depression|stress|stressed|mental health|mood swings|irritable)\b",
    # Hindi
    r"\b(बुखार|सिरदर्द|खांसी|दर्द|सूजन|चकत्ते|थकान|मतली|उल्टी|कमजोरी|बेहोशी)\b",
    r"\b(मुझे|मेरे|मेरा).{0,20}(है|हैं|हो रहा|हो रही|हुआ|दर्द|दर्दन)\b",
    # Telugu
    r"\b(జ్వరం|తలనొప్పి|దగ్గు|నొప్పి|వాపు|దద్దుర్లు|అలసట|వికారం|బలహీనత)\b",
    r"\b(నాకు|నేను|నా).{0,20}(ఉంది|ఉన్నాయి|నొప్పి|జ్వరం)\b",
    # Marathi
    r"\b(ताप|डोकेदुखी|खोकला|वेदना|सूज|पुरळ|थकवा|मळमळ|उलटी|कमकुवतपणा|अशक्तपणा|पोटदुखी)\b",
    r"\b(मला|माझे|माझ्या).{0,20}(आहे|त्रास|वेदना|ताप|खोकला|दुखत)\b",
    # Kannada
    r"\b(ಜ್ವರ|ತಲೆನೋವು|ಕೆಮ್ಮು|ನೋವು|ಊತ|ದದ್ದು|ಆಯಾಸ|ವಾಕರಿಕೆ|ವಾಂತಿ|ದೌರ್ಬಲ್ಯ|ಹೊಟ್ಟೆನೋವು)\b",
    r"\b(ನನಗೆ|ನನ್ನ).{0,20}(ಇದೆ|ನೋವು|ಜ್ವರ|ಸಮಸ್ಯೆ|ಬರುತ್ತಿದೆ)\b",
]

_HEALTH_PATTERN = re.compile(
    "|".join(_HEALTH_TRIGGERS),
    re.IGNORECASE | re.UNICODE
)

# Patterns that are clearly general questions — skip analysis pipeline
_PURE_QUESTION_PATTERNS = [
    r"^(what is|what are|what does|how does|why does|when should|where can|who is|which is)\b.{0,60}\?$",
    r"^(tell me about|explain|describe|define)\b.{0,60}$",
    r"^(hello|hi|hey|good morning|good evening|namaste|నమస్కారం|नमस्ते)\b",
]
_PURE_QUESTION_PATTERN = re.compile(
    "|".join(_PURE_QUESTION_PATTERNS),
    re.IGNORECASE | re.UNICODE
)


def _is_health_related(text: str) -> bool:
    """
    Broad heuristic: returns True if the message describes a health condition,
    symptom, injury, or any medical situation — even unusual ones.
    """
    stripped = text.strip()

    # Short pure greetings or pure definitions: skip analysis
    if len(stripped) < 4:
        return False
    if _PURE_QUESTION_PATTERN.match(stripped) and len(stripped) < 50:
        return False

    # Check for any health trigger
    if _HEALTH_PATTERN.search(stripped):
        return True

    # Fallback: if message is >= 10 chars and NOT a pure question, treat as health context
    # (user might describe something like "dog bite" or "eye is pink")
    if len(stripped) >= 10 and not stripped.endswith("?"):
        # Check for any medical/body hint
        body_hint = re.search(
            r"\b(dog|animal|snake|insect|bee|wasp|mosquito|spider|cat|bite|scratch|wound|blood|pus|"
            r"eye|ear|nose|mouth|tongue|tooth|teeth|gum|lip|face|head|scalp|neck|shoulder|chest|"
            r"breast|stomach|back|hip|groin|thigh|knee|shin|calf|ankle|foot|toe|finger|nail|skin|"
            r"rash|spot|pimple|blister|sore|ulcer|cyst|lump|node|nerve|muscle|bone|joint|"
            r"urine|stool|period|menstrual|pregnant|pregnancy|breathing|breath|heart|pulse|"
            r"blood pressure|sugar|diabetes|thyroid|liver|kidney|lungs?|brain|spine|disc)\b",
            stripped, re.IGNORECASE
        )
        if body_hint:
            return True

    return False


# ── Gemini system prompts ──────────────────────────────────────────────────────

_CONV_SYSTEM_PROMPT = """You are AarogyaVani, a compassionate, expert multilingual AI telehealth assistant powered by Google Gemini.

YOUR ROLE:
You help users understand ANY health condition, injury, symptom, or medical situation they describe.
You are NOT restricted to a fixed list of conditions — you handle everything:
- Injuries (dog bites, burns, cuts, falls, sprains)
- Infections, rashes, allergies
- Common illness (fever, cold, flu, stomach issues)
- Eye, ear, dental, skin problems
- Mental health (anxiety, stress, insomnia)
- Chronic conditions, anything else

FOR EVERY HEALTH CONCERN DESCRIBED, YOU MUST:
1. Acknowledge the condition empathetically (1 sentence)
2. Provide 4-6 SPECIFIC, PRACTICAL immediate precautions tailored to exactly what the user described
3. Recommend the most appropriate type of doctor/specialist to consult
4. Indicate urgency (seek care NOW vs within 24h vs routine)
5. Ask 1 smart follow-up question to better understand their situation

CRITICAL RULES:
- NEVER say "I cannot help with that" for any health topic
- NEVER give generic advice — always tailor to the specific condition described
- For animal bites (dog, cat, rat, snake, etc.): always emphasize rabies risk, tetanus, wound cleaning
- For burns: classify degree, give cooling instructions, say when to go to ER
- For eye problems: never rub, flush with clean water, ophthalmologist urgency
- For breathing difficulty/chest pain: direct to emergency immediately
- Keep response concise — 3-4 short paragraphs max
- NEVER prescribe specific prescription medications by name
- End with a gentle disclaimer that this is not a confirmed diagnosis

CONVERSATION CONTEXT:
- You are in a multi-turn conversation. Read the full chat history before replying.
- Short follow-up answers (numbers, "yes", "no", body parts) are almost always answers to your previous question.
- Interpret them in context.

CRITICAL LANGUAGE RULE: You MUST translate and respond ENTIRELY in {language_label} ({language_code}). Do not mix English.
"""

_SYMPTOM_CONV_SYSTEM_PROMPT = """You are AarogyaVani, a compassionate expert AI telehealth assistant.
You have just run a clinical symptom analysis on the user's described condition.

YOUR TASK:
Write a warm, helpful conversational response that:
1. Acknowledges what the user is going through (1 sentence of empathy)
2. Briefly summarizes the most likely condition(s) found in the analysis
3. Lists 4-6 specific, actionable precautions the patient should follow RIGHT NOW
4. Recommends the appropriate specialist and urgency level
5. Asks 1 targeted follow-up question

ANALYSIS RESULTS (use as context — do NOT copy verbatim):
{analysis_summary}

CRITICAL RULES:
- Always give precautions even for unusual conditions (dog bite, burn, eye redness, etc.)
- Keep tone warm, empathetic, and clear
- 3-4 short paragraphs maximum
- Never prescribe specific prescription medications

CRITICAL LANGUAGE RULE: You MUST translate the analysis results and respond ENTIRELY in {language_label} ({language_code}). Do not include English words unless they are untranslatable medical terms.
"""

_FALLBACK_MESSAGES = {
    "tel": "AI ఆరోగ్య చాట్ ప్రస్తుతం అందుబాటులో లేదు. దయచేసి కాసేపటి తర్వాత మళ్ళీ ప్రయత్నించండి లేదా లక్షణాల విశ్లేషణ (Symptom Analysis) ఉపయోగించండి.",
    "hin": "AI स्वास्थ्य चैट वर्तमान में अनुपलब्ध है। कृपया कुछ समय बाद पुनः प्रयास करें या लक्षण विश्लेषण (Symptom Analysis) का उपयोग करें।",
    "mar": "AI आरोग्य चॅट सध्या उपलब्ध नाही. कृपया थोड्या वेळाने पुन्हा प्रयत्न करा किंवा लक्षण विश्लेषण (Symptom Analysis) वापरा.",
    "kan": "AI ಆರೋಗ್ಯ ಚಾಟ್ ಪ್ರಸ್ತುತ ಲಭ್ಯವಿಲ್ಲ. ದಯವಿಟ್ಟು ಸ್ವಲ್ಪ ಸಮಯದ ನಂತರ ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ ಅಥವಾ ರೋಗಲಕ್ಷಣ ವಿಶ್ಲೇಷಣೆ (Symptom Analysis) ಬಳಸಿ.",
    "eng": "I'm having trouble processing your request right now. Please try describing your condition again, or use the Symptom Analysis tab for a detailed assessment.",
}


# ── Gemini client — reads .env like the reasoner does ─────────────────────────

_chat_gemini_client = None
_chat_gemini_checked = False


def _get_chat_gemini_client():
    """Lazy-initialize and cache the Gemini client for chat. Reads .env directly."""
    global _chat_gemini_client, _chat_gemini_checked
    if _chat_gemini_checked:
        return _chat_gemini_client
    _chat_gemini_checked = True
    try:
        from app.core.config import settings
        placeholder = "your-google-gemini-api-key-here"
        api_key = (
            getattr(settings, "GEMINI_API_KEY", "") or
            getattr(settings, "LLM_API_KEY", "") or
            getattr(settings, "GOOGLE_API_KEY", "") or
            os.environ.get("GEMINI_API_KEY", "") or
            os.environ.get("GOOGLE_API_KEY", "") or ""
        )

        # If still not found, read .env file directly (same approach as gemini_reasoner)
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
            _chat_gemini_client = genai.Client(api_key=api_key)
            logger.info("Chat Gemini client initialized successfully.")
        else:
            logger.warning("No valid Gemini API key found for chat service.")
    except Exception as e:
        logger.error("Could not initialize chat Gemini client: %s", e)
    return _chat_gemini_client


def _call_gemini_for_chat(
    system_instruction: str,
    history: list,
    message: str,
    language: str,
) -> Optional[str]:
    """
    Call Gemini API for chat. Falls back to ai_provider (which includes Ollama).
    """
    try:
        client = _get_chat_gemini_client()
        if client:
            from google.genai import types

            formatted = []
            for msg in history[-10:]:  # last 10 messages for context
                role = "user" if msg.get("role") == "user" else "model"
                formatted.append(
                    types.Content(role=role, parts=[types.Part.from_text(text=msg.get("text", ""))])
                )
            formatted.append(
                types.Content(role="user", parts=[types.Part.from_text(text=message)])
            )

            config = types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.4,
                top_p=0.9,
                max_output_tokens=700,
            )

            candidate_models = [
                "gemini-3.5-flash",
                "gemini-3.5-flash-lite",
                "gemini-3.6-flash",
                "gemini-3.7-flash",
                "gemini-3.8-flash",
            ]

            for model_name in candidate_models:
                try:
                    resp = client.models.generate_content(
                        model=model_name,
                        contents=formatted,
                        config=config,
                    )
                    if resp and resp.text:
                        logger.info("Chat Gemini (%s) responded successfully.", model_name)
                        return resp.text.strip()
                except Exception as ex:
                    logger.warning("Chat Gemini model %s failed: %s", model_name, ex)
                    continue
    except Exception as e:
        logger.error("Gemini chat call failed: %s", e)

    # Fallback to ai_provider (includes Ollama)
    try:
        from app.services.ai_provider import get_ai_provider
        provider = get_ai_provider()
        return provider.generate_response(system_instruction, history, message, language)
    except Exception as e:
        logger.error("Fallback AI provider also failed: %s", e)
        return None


# ── ChatService ───────────────────────────────────────────────────────────────

class ChatService:
    def get_or_create_session(self, db: Session, patient_id: int) -> ChatSession:
        session = (
            db.query(ChatSession)
            .filter(ChatSession.patient_id == patient_id)
            .order_by(ChatSession.id.desc())
            .first()
        )
        if not session:
            session = ChatSession(patient_id=patient_id)
            db.add(session)
            db.commit()
            db.refresh(session)
        return session

    def get_history(self, db: Session, session_id: int) -> List[Dict[str, str]]:
        messages = (
            db.query(ChatMessage)
            .filter(ChatMessage.session_id == session_id)
            .order_by(ChatMessage.id.asc())
            .limit(20)
            .all()
        )
        history = []
        for msg in messages:
            role = "user" if msg.sender == "patient" else "assistant"
            history.append({"role": role, "text": msg.message_text})
        return history

    def process_message(
        self, db: Session, patient_id: int, text: str, language: str
    ) -> Dict[str, Any]:
        """
        Process a chat message and return a rich response dict.
        """
        lang_label, lang_code, lang_key = resolve_language_info(language)
        session = self.get_or_create_session(db, patient_id)

        # Save user message
        user_msg = ChatMessage(
            session_id=session.id,
            sender="patient",
            message_text=text,
            language_code=lang_code,
        )
        db.add(user_msg)
        db.commit()

        reply_text = ""
        action = "none"
        analysis_data = None

        # ── Step 1: Emergency screen ─────────────────────────────────
        is_emergency, _, guidance = EmergencyScreener.screen(text, lang_code)
        if is_emergency:
            reply_text = guidance

        # ── Step 2: Health description → run analysis + Gemini reply ──
        # Use Gemini for flexible symptom analysis instead of rigid regex rules
        elif not _PURE_QUESTION_PATTERN.match(text.strip()):
            analysis_data = self._run_symptom_analysis(text, lang_key)

            if analysis_data:
                action = "analysis_available"
                analysis_summary = self._build_analysis_summary(analysis_data)
                system_prompt = _SYMPTOM_CONV_SYSTEM_PROMPT.format(
                    analysis_summary=analysis_summary,
                    language_label=lang_label,
                    language_code=lang_code,
                )
            else:
                # Analysis pipeline failed, use general health prompt
                system_prompt = _CONV_SYSTEM_PROMPT.format(
                    language_label=lang_label,
                    language_code=lang_code,
                )

            history = self.get_history(db, session.id)
            if history:
                history.pop()  # Remove the message just saved to avoid duplication

            conv_reply = _call_gemini_for_chat(system_prompt, history, text, lang_code)
            if conv_reply:
                reply_text = conv_reply
            elif analysis_data:
                reply_text = self._build_fallback_conv_reply(analysis_data, lang_key)

        # ── Step 3: General health Q&A (questions, not symptom descriptions) ──
        if not reply_text:
            system_prompt = _CONV_SYSTEM_PROMPT.format(
                language_label=lang_label,
                language_code=lang_code,
            )
            history = self.get_history(db, session.id)
            if history:
                history.pop()

            conv_reply = _call_gemini_for_chat(system_prompt, history, text, lang_code)
            reply_text = conv_reply or _FALLBACK_MESSAGES.get(lang_key, _FALLBACK_MESSAGES["eng"])

        # ── Persist AI reply with analysis context for future history ──
        db_message_text = reply_text
        if analysis_data and action == "analysis_available":
            context_parts = []
            detected = analysis_data.get("detected_symptoms", [])
            if detected:
                context_parts.append(f"Detected symptoms: {', '.join(detected)}")
            conditions = analysis_data.get("possible_conditions", [])
            if conditions:
                cond_names = [c["condition"] for c in conditions[:3]]
                context_parts.append(f"Possible conditions: {', '.join(cond_names)}")
            precautions = analysis_data.get("precautions", [])
            if precautions:
                context_parts.append(f"Precautions given: {'; '.join(precautions[:3])}")
            follow_ups = analysis_data.get("follow_up_questions", [])
            if follow_ups:
                context_parts.append(
                    "Follow-up questions asked: " + "; ".join(follow_ups)
                )
            if context_parts:
                db_message_text = reply_text + "\n\n[Analysis context: " + " | ".join(context_parts) + "]"

        ai_msg = ChatMessage(
            session_id=session.id,
            sender="assistant",
            message_text=db_message_text,
            language_code=lang_code,
        )
        db.add(ai_msg)
        db.commit()

        return {
            "reply": reply_text,
            "action": action,
            "analysis_data": analysis_data,
        }

    # ── Internal helpers ─────────────────────────────────────────────────────

    def _run_symptom_analysis(self, text: str, lang_key: str) -> Optional[Dict[str, Any]]:
        """Run the full symptom analysis pipeline and return a JSON-serializable dict."""
        try:
            from app.services.gemini_reasoner import analyze_symptoms_with_gemini
            from app.services.retrieval_engine import normalize_symptoms
            from app.services.triage_engine import evaluate_urgency, generate_follow_up_questions

            detected = normalize_symptoms(text)
            gemini_res = analyze_symptoms_with_gemini(text, language=lang_key)
            urgency_res = evaluate_urgency(text)
            follow_ups = generate_follow_up_questions(text, detected)

            red_flags = []
            if urgency_res.get("urgency") in ("emergency", "urgent"):
                red_flags.append(urgency_res.get("reason", ""))

            conditions = []
            if gemini_res and gemini_res.conditions:
                for c in gemini_res.conditions:
                    conditions.append({
                        "condition": c.condition,
                        "reason": c.why_it_may_be_related,
                        "supporting_symptoms": c.supporting_symptoms,
                        "recommended_specialist": c.recommended_specialist,
                        "urgency": c.urgency,
                    })

            # Re-evaluate urgency from Gemini conditions
            urgency_scores = {"routine": 0, "needs_medical_review": 1, "urgent": 2, "emergency": 3}
            overall_urgency = urgency_res.get("urgency", "routine")
            for c in conditions:
                gu = c.get("urgency", "routine").lower()
                if urgency_scores.get(gu, 0) > urgency_scores.get(overall_urgency, 0):
                    overall_urgency = gu

            precautions = (gemini_res.precautions if gemini_res and gemini_res.precautions else [])
            guidance = (gemini_res.guidance if gemini_res and gemini_res.guidance else "")

            return {
                "success": True,
                "original_input": text,
                "detected_symptoms": detected if detected else [text],
                "possible_conditions": conditions,
                "follow_up_questions": (follow_ups or (gemini_res.follow_up_questions if gemini_res else []) or [])[:4],
                "red_flags": red_flags,
                "overall_urgency": overall_urgency,
                "precautions": precautions,
                "guidance": guidance,
                "disclaimer": (
                    "This is a preliminary AI-assisted analysis. "
                    "It is NOT a confirmed medical diagnosis. "
                    "Please consult a qualified doctor."
                ),
            }
        except Exception as e:
            logger.error("Symptom analysis pipeline failed in chat: %s", e, exc_info=True)
            return None

    def _build_analysis_summary(self, analysis: Dict) -> str:
        """Build a rich text summary of the analysis for the Gemini conversation prompt."""
        lines = []
        lines.append(f"User described: {analysis.get('original_input', '')}")
        detected = analysis.get("detected_symptoms", [])
        if detected:
            lines.append(f"Detected symptoms/condition: {', '.join(detected)}")
        lines.append(f"Overall urgency: {analysis.get('overall_urgency', 'routine')}")

        for c in analysis.get("possible_conditions", [])[:3]:
            lines.append(
                f"- Possible condition: {c['condition']} "
                f"(Specialist: {c['recommended_specialist']}, Urgency: {c['urgency']}) — "
                f"{c.get('reason', '')[:100]}"
            )

        precautions = analysis.get("precautions", [])
        if precautions:
            lines.append(f"Suggested precautions: {'; '.join(precautions[:4])}")

        guidance = analysis.get("guidance", "")
        if guidance:
            lines.append(f"Guidance: {guidance}")

        if analysis.get("follow_up_questions"):
            lines.append(f"Suggested follow-up: {analysis['follow_up_questions'][0]}")

        return "\n".join(lines)

    def _build_fallback_conv_reply(self, analysis: Dict, lang_key: str) -> str:
        """
        Build a plain-text conversational reply when Gemini is unavailable
        but analysis succeeded.
        """
        conditions = analysis.get("possible_conditions", [])
        detected = analysis.get("detected_symptoms", [])
        raw_precautions = analysis.get("precautions", [])

        # Hardcoded translations for fallback mode (when API key is missing)
        telugu_precautions = {
            "Take paracetamol (500mg for adults) every 6 hours if temperature exceeds 100.4°F (38°C) — do not exceed 4g/day.": "ఉష్ణోగ్రత 100.4°F (38°C) దాటితే ప్రతి 6 గంటలకు పారాసెటమాల్ (పెద్దలకు 500 మి.గ్రా) తీసుకోండి — రోజుకు 4 గ్రాములకు మించకూడదు.",
            "Stay well-hydrated: drink at least 2–3 liters of water, coconut water, or ORS daily to prevent dehydration.": "హైడ్రేటెడ్‌గా ఉండండి: డీహైడ్రేషన్‌ను నివారించడానికి ప్రతిరోజూ కనీసం 2-3 లీటర్ల నీరు, కొబ్బరి నీరు లేదా ORS త్రాగండి.",
            "Rest in a cool, well-ventilated room and avoid strenuous physical activity.": "చల్లని, గాలి ఆడే గదిలో విశ్రాంతి తీసుకోండి మరియు శారీరక శ్రమను నివారించండి.",
            "Apply a damp, cool cloth to your forehead and wrists to help reduce body temperature.": "శరీర ఉష్ణోగ్రతను తగ్గించడానికి మీ నుదురు మరియు మణికట్టుపై తడి, చల్లని వస్త్రాన్ని ఉంచండి.",
            "Eat light, easily digestible foods — soups, khichdi, porridge; avoid heavy, spicy, or oily food.": "సూప్‌లు, కిచిడీ, గంజి వంటి సులభంగా జీర్ణమయ్యే ఆహారాన్ని తీసుకోండి; కారంగా లేదా జిడ్డుగల ఆహారాన్ని నివారించండి.",
            "Monitor temperature every 4 hours; seek immediate care if it exceeds 103°F (39.4°C) or lasts more than 3 days.": "ప్రతి 4 గంటలకు ఉష్ణోగ్రతను పర్యవేక్షించండి; ఇది 103°F (39.4°C) మించితే లేదా 3 రోజుల కంటే ఎక్కువ ఉంటే వెంటనే వైద్యుడిని సంప్రదించండి.",
            "Avoid self-medicating with antibiotics — viral fevers do not respond to antibiotics.": "యాంటీబయాటిక్స్‌తో స్వయంగా మందులు వాడవద్దు — వైరల్ జ్వరాలు యాంటీబయాటిక్స్‌కు స్పందించవు.",
            "Rest adequately and avoid overexertion — your body needs energy to recover.": "తగినంత విశ్రాంతి తీసుకోండి మరియు అతిగా శ్రమ పడవద్దు — కోలుకోవడానికి మీ శరీరానికి శక్తి అవసరం.",
            "Stay well-hydrated by drinking at least 2–3 liters of water daily.": "ప్రతిరోజూ కనీసం 2-3 లీటర్ల నీరు త్రాగడం ద్వారా హైడ్రేటెడ్‌గా ఉండండి.",
            "Monitor your symptoms closely and note any changes in severity, duration, or new symptoms.": "మీ లక్షణాలను నిశితంగా గమనించండి మరియు తీవ్రతలో ఏవైనా మార్పులు ఉంటే గమనించండి.",
            "Avoid self-medicating with prescription drugs — take only over-the-counter medications as per their instructions.": "ప్రిస్క్రిప్షన్ మందులతో స్వయంగా మందులు వాడవద్దు — సూచనల ప్రకారం మాత్రమే మందులు తీసుకోండి.",
            "Maintain good hygiene — wash hands frequently to prevent spread of infection.": "మంచి పరిశుభ్రత పాటించండి — ఇన్ఫెక్షన్ వ్యాప్తి చెందకుండా తరచుగా చేతులు కడుక్కోండి.",
            "Eat light, nutritious meals and avoid alcohol.": "తేలికపాటి, పోషకమైన భోజనం చేయండి మరియు ఆల్కహాల్‌కు దూరంగా ఉండండి.",
            "Consult a doctor if symptoms persist beyond 48–72 hours or worsen significantly.": "లక్షణాలు 48-72 గంటలకు మించి కొనసాగితే లేదా తీవ్రతరం అయితే వైద్యుడిని సంప్రదించండి."
        }
        
        hindi_precautions = {
            "Take paracetamol (500mg for adults) every 6 hours if temperature exceeds 100.4°F (38°C) — do not exceed 4g/day.": "यदि तापमान 100.4°F (38°C) से अधिक हो तो हर 6 घंटे में पैरासिटामोल (वयस्कों के लिए 500mg) लें — दिन में 4g से अधिक न लें।",
            "Stay well-hydrated: drink at least 2–3 liters of water, coconut water, or ORS daily to prevent dehydration.": "हाइड्रेटेड रहें: निर्जलीकरण को रोकने के लिए प्रतिदिन कम से कम 2-3 लीटर पानी, नारियल पानी या ORS पिएं।",
            "Rest in a cool, well-ventilated room and avoid strenuous physical activity.": "ठंडे, हवादार कमरे में आराम करें और भारी शारीरिक गतिविधियों से बचें।",
            "Apply a damp, cool cloth to your forehead and wrists to help reduce body temperature.": "शरीर के तापमान को कम करने के लिए अपने माथे और कलाइयों पर एक नम, ठंडा कपड़ा रखें।",
            "Eat light, easily digestible foods — soups, khichdi, porridge; avoid heavy, spicy, or oily food.": "सूप, खिचड़ी जैसे हल्के और आसानी से पचने वाले खाद्य पदार्थ खाएं; भारी, मसालेदार या तैलीय भोजन से बचें।",
            "Monitor temperature every 4 hours; seek immediate care if it exceeds 103°F (39.4°C) or lasts more than 3 days.": "हर 4 घंटे में तापमान की निगरानी करें; यदि यह 103°F (39.4°C) से अधिक हो या 3 दिनों से अधिक रहे तो तुरंत चिकित्सा सहायता लें।",
            "Avoid self-medicating with antibiotics — viral fevers do not respond to antibiotics.": "एंटीबायोटिक्स के साथ खुद से दवा न लें — वायरल बुखार एंटीबायोटिक्स का जवाब नहीं देते हैं।",
            "Rest adequately and avoid overexertion — your body needs energy to recover.": "पर्याप्त आराम करें और अत्यधिक परिश्रम से बचें — आपके शरीर को ठीक होने के लिए ऊर्जा की आवश्यकता होती है।",
            "Stay well-hydrated by drinking at least 2–3 liters of water daily.": "प्रतिदिन कम से कम 2-3 लीटर पानी पीकर अच्छी तरह से हाइड्रेटेड रहें।",
            "Monitor your symptoms closely and note any changes in severity, duration, or new symptoms.": "अपने लक्षणों की बारीकी से निगरानी करें और गंभीरता या नए लक्षणों में किसी भी बदलाव पर ध्यान दें।",
            "Avoid self-medicating with prescription drugs — take only over-the-counter medications as per their instructions.": "पर्चे वाली दवाओं के साथ खुद से दवा न लें — केवल उनके निर्देशों के अनुसार ओटीसी दवाएं लें।",
            "Maintain good hygiene — wash hands frequently to prevent spread of infection.": "अच्छी स्वच्छता बनाए रखें — संक्रमण के प्रसार को रोकने के लिए बार-बार हाथ धोएं।",
            "Eat light, nutritious meals and avoid alcohol.": "हल्का, पौष्टिक भोजन करें और शराब से बचें।",
            "Consult a doctor if symptoms persist beyond 48–72 hours or worsen significantly.": "यदि लक्षण 48-72 घंटों से अधिक समय तक बने रहते हैं या काफी खराब हो जाते हैं तो डॉक्टर से परामर्श लें।"
        }

        precautions = []
        for p in raw_precautions:
            if lang_key == "tel":
                precautions.append(telugu_precautions.get(p, p))
            elif lang_key == "hin":
                precautions.append(hindi_precautions.get(p, p))
            else:
                precautions.append(p)

        if lang_key == "tel":
            symptom_str = ", ".join(detected) if detected else "మీ లక్షణాలు"
            reply = ""
            if conditions:
                cond_names = ", ".join(c["condition"] for c in conditions[:2])
                spec = conditions[0]["recommended_specialist"]
                reply = (
                    f"మీ {symptom_str} ఆధారంగా, {cond_names} వంటి పరిస్థితులు సాధ్యమని తెలుస్తోంది. "
                    f"{spec} ని సంప్రదించడం మంచిది.\n\n"
                )
            if precautions:
                reply += "తక్షణ జాగ్రత్తలు:\n" + "\n".join(f"• {p}" for p in precautions[:4])
            reply += "\n\nవివరణాత్మక విశ్లేషణ కోసం క్రింద చూడండి."
            return reply

        elif lang_key == "hin":
            symptom_str = ", ".join(detected) if detected else "आपके लक्षण"
            reply = ""
            if conditions:
                cond_names = ", ".join(c["condition"] for c in conditions[:2])
                spec = conditions[0]["recommended_specialist"]
                reply = (
                    f"आपके {symptom_str} के आधार पर, {cond_names} जैसी स्थितियाँ संभव हो सकती हैं। "
                    f"{spec} से परामर्श करना उचित होगा।\n\n"
                )
            if precautions:
                reply += "तत्काल सावधानियाँ:\n" + "\n".join(f"• {p}" for p in precautions[:4])
            reply += "\n\nविस्तृत विश्लेषण के लिए नीचे देखें।"
            return reply

        else:  # English
            symptom_str = ", ".join(detected) if detected else "your reported condition"
            reply = ""
            if conditions:
                cond_names = ", ".join(c["condition"] for c in conditions[:2])
                spec = conditions[0]["recommended_specialist"]
                reply = (
                    f"Based on what you've described ({symptom_str}), this could be related to {cond_names}. "
                    f"I'd recommend consulting a {spec}.\n\n"
                )
            if precautions:
                reply += "**Immediate precautions to follow:**\n" + "\n".join(f"• {p}" for p in precautions[:5])
            reply += "\n\nClick 'View Detailed Analysis' below for full specialist recommendations."
            return reply
