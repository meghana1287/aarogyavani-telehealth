import os
from typing import Optional, List
from pydantic_settings import BaseSettings
import logging
from pydantic import ConfigDict, Field, field_validator


class Settings(BaseSettings):
    model_config = ConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    PROJECT_NAME: str = "AarogyaVani Telehealth Platform"
    VERSION: str = "1.0.0"
    API_V1_PREFIX: str = "/api"

    # Database
    DATABASE_URL: str = Field(default=f"sqlite:///{os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'telehealth.db').replace(chr(92), '/')}")

    # Websites allowed to call this API (comma separated). Empty = local development defaults.
    CORS_ORIGINS: str = Field(default="")

    # Public admin sign-up is disabled unless this is set to true (use only on your own computer).
    ALLOW_ADMIN_REGISTRATION: bool = Field(default=False)

    @field_validator("DATABASE_URL")
    @classmethod
    def _fix_postgres_scheme(cls, v: str) -> str:
        # Hosts give "postgres://..." or "postgresql://...". Name the driver explicitly
        # (psycopg v3) so it works on every SQLAlchemy version.
        for prefix in ("postgres://", "postgresql://"):
            if v.startswith(prefix):
                return "postgresql+psycopg://" + v[len(prefix):]
        return v

    @property
    def cors_origins_list(self) -> List[str]:
        local = [
            "http://localhost:3000", "http://127.0.0.1:3000",
            "http://localhost:5173", "http://127.0.0.1:5173",
        ]
        extra = [o.strip().rstrip("/") for o in self.CORS_ORIGINS.split(",") if o.strip()]
        return local + extra

    # JWT & Security
    JWT_SECRET: str = Field(default="super_secret_jwt_key_telehealth_miniproject_2026_change_in_production")
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Localization
    DEFAULT_LANGUAGE: str = "eng"
    SUPPORTED_LANGUAGES: List[str] = ["eng", "tel", "hin", "mar", "kan"]

    # External AI / LLM
    GEMINI_API_KEY: str = Field(default="")
    LLM_API_KEY: Optional[str] = Field(default=None)
    GOOGLE_API_KEY: Optional[str] = Field(default=None)
    OLLAMA_BASE_URL: str = Field(default="http://localhost:11434")
    OLLAMA_MODEL: str = Field(default="qwen2.5:0.5b")


settings = Settings()

if settings.JWT_SECRET.startswith("super_secret_jwt_key"):
    logging.getLogger(__name__).warning(
        "JWT_SECRET is not set - using the insecure built-in default. "
        "Set JWT_SECRET in your environment before going live."
    )
