from __future__ import annotations

import os
from pathlib import Path
from typing import List

from dotenv import find_dotenv, load_dotenv

# Load a .env file from the project root or backend directory if present.
load_dotenv(find_dotenv(usecwd=True))

BASE_DIR = Path(__file__).resolve().parents[1]
DEFAULT_DB_PATH = BASE_DIR / "data" / "mindwall.db"


def _split_csv(value: str | None, default: list[str]) -> list[str]:
    if not value:
        return default
    return [item.strip() for item in value.split(",") if item.strip()]


class Settings:
    """Application settings pulled from environment variables.

    Keep this class intentionally lightweight so the project does not depend on
    pydantic-settings. The assignment focuses on the product workflow, not on
    configuration plumbing.
    """

    app_name: str = os.getenv("APP_NAME", "MindWall AI Note Wall")
    app_env: str = os.getenv("APP_ENV", "development")
    db_path: str = os.getenv("DB_PATH", str(DEFAULT_DB_PATH))

    cors_origins: List[str] = _split_csv(
        os.getenv("CORS_ORIGINS"),
        [
            "http://localhost:5173",
            "http://127.0.0.1:5173",
            "http://localhost:3000",
            "http://127.0.0.1:3000",
        ],
    )

    llm_provider: str = os.getenv("LLM_PROVIDER", "openai")
    openai_api_key: str | None = os.getenv("OPENAI_API_KEY")
    openai_base_url: str | None = os.getenv("OPENAI_BASE_URL") or None
    model_name: str = os.getenv("MODEL_NAME", "gpt-4o-mini")
    llm_temperature: float = float(os.getenv("LLM_TEMPERATURE", "0.7"))
    llm_timeout: int = int(os.getenv("LLM_TIMEOUT", "40"))
    enable_llm_fallback: bool = os.getenv("ENABLE_LLM_FALLBACK", "true").lower() in {
        "1",
        "true",
        "yes",
        "on",
    }

    max_history_notes: int = int(os.getenv("MAX_HISTORY_NOTES", "10"))


settings = Settings()
