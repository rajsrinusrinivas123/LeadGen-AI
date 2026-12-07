"""Application configuration loaded exclusively from environment variables."""

import os
from functools import lru_cache
from pathlib import Path
from typing import List
from dotenv import load_dotenv

# Load .env from project root or backend directory if present
_ROOT_DIR = Path(__file__).resolve().parents[2]
for env_candidate in [_ROOT_DIR / ".env", _ROOT_DIR / "backend" / ".env"]:
    if env_candidate.exists():
        load_dotenv(env_candidate)
        break


class Settings:
    """Centralized settings read from environment variables."""

    def __init__(self) -> None:
        default_db = f"sqlite:///{(_ROOT_DIR / 'backend' / 'leadgen_ai.db').as_posix()}"
        self.database_url: str = os.getenv("DATABASE_URL") or default_db
        self.jwt_secret: str = os.getenv("JWT_SECRET") or "dev-only-ephemeral-secret-change-in-production"
        self.jwt_algorithm: str = os.getenv("JWT_ALGORITHM", "HS256")
        self.jwt_expire_minutes: int = int(os.getenv("JWT_EXPIRE_MINUTES", "1440"))

        self.gemini_api_key: str = os.getenv("GEMINI_API_KEY", "").strip()
        self.gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()

        self.search_api_key: str = os.getenv("SEARCH_API_KEY", "").strip()
        self.search_engine_id: str = os.getenv("SEARCH_ENGINE_ID", "").strip()

        self.email_verification_api_key: str = os.getenv("EMAIL_VERIFICATION_API_KEY", "").strip()
        self.email_verification_provider: str = os.getenv("EMAIL_VERIFICATION_PROVIDER", "hunter").strip()

        self.linkedin_access_token: str = os.getenv("LINKEDIN_ACCESS_TOKEN", "").strip()
        self.b2b_provider_api_key: str = os.getenv("B2B_PROVIDER_API_KEY", "").strip()

        origins_raw = os.getenv(
            "CORS_ORIGINS",
            "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000",
        )
        self.cors_origins: List[str] = [o.strip() for o in origins_raw.split(",") if o.strip()]
        self.rate_limit_seconds: float = float(os.getenv("RATE_LIMIT_SECONDS", "1.0"))
        self.enable_demo_fallback: bool = os.getenv("ENABLE_DEMO_FALLBACK", "true").lower() in {
            "1",
            "true",
            "yes",
        }


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached application settings instance."""
    return Settings()
