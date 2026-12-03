"""Application settings.

API keys come from two places (in this order):
1. Environment variables / backend/.env file  (best for deployment)
2. Keys the user saved from the Settings page (stored in SQLite)

We never hardcode a real key anywhere in the code.
"""
import os
from pathlib import Path

from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BACKEND_DIR / ".env")

# SQLite file lives next to the backend. Swap this URL for PostgreSQL later,
# e.g. postgresql+psycopg2://user:pass@localhost:5432/aru
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{BACKEND_DIR / 'aru.db'}")

# Environment variable names for each provider's API key.
ENV_KEY_NAMES = {
    "gemini": "GEMINI_API_KEY",
    "groq": "GROQ_API_KEY",
    "openrouter": "OPENROUTER_API_KEY",
    "anthropic": "ANTHROPIC_API_KEY",
    "openai": "OPENAI_API_KEY",
    "xai": "XAI_API_KEY",
    "mistral": "MISTRAL_API_KEY",
    "deepseek": "DEEPSEEK_API_KEY",
    "cohere": "COHERE_API_KEY",
    "perplexity": "PERPLEXITY_API_KEY",
    "custom": "CUSTOM_API_KEY",
    # "ollama" needs no key (local server).
}


def env_key(provider: str) -> str | None:
    """Return the API key from the environment, or None."""
    name = ENV_KEY_NAMES.get(provider)
    if not name:
        return None
    value = os.getenv(name, "").strip()
    return value or None
