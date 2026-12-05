from abc import ABC, abstractmethod
import os
import logging
import requests
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)

class AIProvider(ABC):
    @abstractmethod
    def generate_response(self, system_instruction: str, history: List[Dict[str, str]], new_message: str, language: str = "eng") -> str:
        pass

from app.core.config import settings

class GeminiProvider(AIProvider):
    def __init__(self, api_key: str):
        self.api_key = api_key
        try:
            from google import genai
            self.client = genai.Client(api_key=self.api_key)
        except Exception as e:
            logger.error(f"Failed to initialize Google GenAI client: {e}")
            self.client = None

    def is_available(self) -> bool:
        return self.client is not None and bool(self.api_key) and self.api_key != "your-google-gemini-api-key-here"

    def generate_response(self, system_instruction: str, history: List[Dict[str, str]], new_message: str, language: str = "eng") -> str:
        if not self.client:
            raise RuntimeError("Gemini Client not initialized.")

        from google.genai import types

        formatted_contents = []
        for msg in history:
            role = "user" if msg.get("role") == "user" else "model"
            formatted_contents.append(
                types.Content(role=role, parts=[types.Part.from_text(text=msg.get("text", ""))])
            )

        formatted_contents.append(
            types.Content(role="user", parts=[types.Part.from_text(text=new_message)])
        )

        config_plain = types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=0.3,
            top_p=0.85,
        )

        candidate_models = [
            'gemini-3.5-flash',
            'gemini-3.5-flash-lite',
            'gemini-3.6-flash',
            'gemini-3.7-flash',
            'gemini-3.8-flash',
        ]

        for model_name in candidate_models:
            try:
                response = self.client.models.generate_content(
                    model=model_name,
                    contents=formatted_contents,
                    config=config_plain
                )
                if response and response.text:
                    return response.text.strip()
            except Exception as ex:
                logger.warning(f"Gemini model {model_name} failed: {ex}")
                continue

        raise RuntimeError("All Gemini models failed.")


class OllamaProvider(AIProvider):
    def __init__(self, base_url: str = "http://localhost:11434", model: str = "qwen2.5:0.5b"):
        self.base_url = base_url.rstrip("/")
        self.model = model

    def is_available(self) -> bool:
        try:
            r = requests.get(f"{self.base_url}/api/tags", timeout=1.5)
            if r.status_code == 200:
                models = [m.get("name", "") for m in r.json().get("models", [])]
                if any(self.model in m for m in models) or len(models) > 0:
                    return True
            return False
        except Exception:
            return False

    def generate_response(self, system_instruction: str, history: List[Dict[str, str]], new_message: str, language: str = "eng") -> str:
        messages = [{"role": "system", "content": system_instruction}]
        for msg in history:
            role = "user" if msg.get("role") == "user" else "assistant"
            messages.append({"role": role, "content": msg.get("text", "")})
        messages.append({"role": "user", "content": new_message})

        try:
            payload = {
                "model": self.model,
                "messages": messages,
                "stream": False,
                "options": {
                    "temperature": 0.3,
                    "num_predict": 300
                }
            }
            resp = requests.post(f"{self.base_url}/api/chat", json=payload, timeout=10.0)
            if resp.status_code == 200:
                content = resp.json().get("message", {}).get("content", "")
                if content:
                    return content.strip()
            raise RuntimeError(f"Ollama returned status {resp.status_code}: {resp.text}")
        except Exception as e:
            logger.error(f"Ollama generation failed: {e}")
            raise e


class HybridAIProvider(AIProvider):
    """
    Intelligent Hybrid Provider:
    1. Checks for configured GEMINI_API_KEY / LLM_API_KEY / GOOGLE_API_KEY.
    2. Falls back seamlessly to local Ollama if no cloud key is provided or if network fails.
    3. Raises clear error if neither service is functional.
    """
    def __init__(self):
        # Resolve API key from settings or OS environment
        self.api_key = (
            settings.GEMINI_API_KEY or
            getattr(settings, "LLM_API_KEY", None) or
            getattr(settings, "GOOGLE_API_KEY", None) or
            os.environ.get("GEMINI_API_KEY") or
            os.environ.get("LLM_API_KEY") or
            os.environ.get("GOOGLE_API_KEY") or
            ""
        )
        self.gemini_provider = GeminiProvider(self.api_key) if self.api_key and self.api_key != "your-google-gemini-api-key-here" else None
        self.ollama_provider = OllamaProvider(
            base_url=getattr(settings, "OLLAMA_BASE_URL", "http://localhost:11434"),
            model=getattr(settings, "OLLAMA_MODEL", "qwen2.5:0.5b")
        )

    def generate_response(self, system_instruction: str, history: List[Dict[str, str]], new_message: str, language: str = "eng") -> str:
        # 1. Try Gemini Provider if configured
        if self.gemini_provider and self.gemini_provider.is_available():
            try:
                logger.info("Routing query to Gemini cloud provider...")
                return self.gemini_provider.generate_response(system_instruction, history, new_message, language)
            except Exception as e:
                logger.warning(f"Gemini cloud generation failed, trying local fallback: {e}")

        # 2. Try Ollama Local Provider
        if self.ollama_provider.is_available():
            try:
                logger.info(f"Routing query to local Ollama provider ({self.ollama_provider.model})...")
                return self.ollama_provider.generate_response(system_instruction, history, new_message, language)
            except Exception as e:
                logger.error(f"Ollama local generation failed: {e}")

        # 3. Neither provider available
        raise RuntimeError("No operational LLM provider available.")


def get_ai_provider() -> AIProvider:
    return HybridAIProvider()
