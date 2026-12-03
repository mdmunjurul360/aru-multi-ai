"""Provider registry + model catalog.

MODEL_CATALOG is the single place that defines which models appear in the
UI dropdown, grouped by provider. To add/remove a model, edit this list.
Model ids must match what each provider's API expects.
"""
from sqlalchemy.orm import Session

from ..config import env_key
from ..models import ApiKeySetting
from .anthropic import AnthropicProvider
from .base import BaseProvider
from .cohere import CohereProvider
from .custom import CustomProvider
from .deepseek import DeepSeekProvider
from .gemini import GeminiProvider
from .groq import GroqProvider
from .mistral import MistralProvider
from .ollama import OllamaProvider
from .openai_provider import OpenAIProvider
from .openrouter import OpenRouterProvider
from .perplexity import PerplexityProvider
from .xai import XAIProvider

PROVIDER_CLASSES: dict[str, type[BaseProvider]] = {
    "gemini": GeminiProvider,
    "groq": GroqProvider,
    "openrouter": OpenRouterProvider,
    "anthropic": AnthropicProvider,
    "openai": OpenAIProvider,
    "xai": XAIProvider,
    "mistral": MistralProvider,
    "deepseek": DeepSeekProvider,
    "cohere": CohereProvider,
    "perplexity": PerplexityProvider,
    "custom": CustomProvider,
    "ollama": OllamaProvider,
}

# free=True means the model can be used on that provider's free tier.
MODEL_CATALOG: list[dict] = [
    # --- Google Gemini (free key from Google AI Studio) ---
    {"provider": "gemini", "model": "gemini-2.5-flash", "name": "Gemini 2.5 Flash", "free": True, "note": "Fast, free tier"},
    {"provider": "gemini", "model": "gemini-2.5-flash-lite", "name": "Gemini 2.5 Flash-Lite", "free": True, "note": "Lightest, free tier"},
    {"provider": "gemini", "model": "gemini-2.5-pro", "name": "Gemini 2.5 Pro", "free": True, "note": "Strongest, small free quota"},
    # --- Groq (free key) ---
    {"provider": "groq", "model": "llama-3.3-70b-versatile", "name": "Llama 3.3 70B (Groq)", "free": True, "note": "Very fast"},
    {"provider": "groq", "model": "llama-3.1-8b-instant", "name": "Llama 3.1 8B (Groq)", "free": True, "note": "Fastest, light"},
    # --- OpenRouter (free models end with :free; list changes often) ---
    {"provider": "openrouter", "model": "deepseek/deepseek-chat-v3-0324:free", "name": "DeepSeek V3 (free)", "free": True, "note": "OpenRouter free"},
    {"provider": "openrouter", "model": "meta-llama/llama-3.3-70b-instruct:free", "name": "Llama 3.3 70B (free)", "free": True, "note": "OpenRouter free"},
    # --- Anthropic Claude (needs paid API key) ---
    {"provider": "anthropic", "model": "claude-sonnet-4-5", "name": "Claude Sonnet 4.5", "free": False, "note": "Needs Claude API key"},
    {"provider": "anthropic", "model": "claude-haiku-4-5", "name": "Claude Haiku 4.5", "free": False, "note": "Needs Claude API key"},
    # --- OpenAI ChatGPT (needs paid API key) ---
    {"provider": "openai", "model": "gpt-4o-mini", "name": "GPT-4o mini", "free": False, "note": "Needs OpenAI API key"},
    {"provider": "openai", "model": "gpt-4o", "name": "GPT-4o", "free": False, "note": "Needs OpenAI API key"},
    # --- xAI Grok (needs paid API key) ---
    {"provider": "xai", "model": "grok-3-mini", "name": "Grok 3 Mini", "free": False, "note": "Needs xAI API key"},
    {"provider": "xai", "model": "grok-3", "name": "Grok 3", "free": False, "note": "Needs xAI API key"},
    # --- Mistral (free tier exists on La Plateforme) ---
    {"provider": "mistral", "model": "mistral-small-latest", "name": "Mistral Small", "free": True, "note": "Free tier available"},
    {"provider": "mistral", "model": "mistral-large-latest", "name": "Mistral Large", "free": False, "note": "Needs Mistral API key"},
    # --- DeepSeek ---
    {"provider": "deepseek", "model": "deepseek-chat", "name": "DeepSeek Chat", "free": False, "note": "Needs DeepSeek API key"},
    {"provider": "deepseek", "model": "deepseek-reasoner", "name": "DeepSeek Reasoner", "free": False, "note": "Needs DeepSeek API key"},
    # --- Cohere ---
    {"provider": "cohere", "model": "command-r-08-2024", "name": "Command R", "free": False, "note": "Needs Cohere API key"},
    {"provider": "cohere", "model": "command-r-plus-08-2024", "name": "Command R+", "free": False, "note": "Needs Cohere API key"},
    # --- Perplexity (search-grounded) ---
    {"provider": "perplexity", "model": "sonar", "name": "Sonar", "free": False, "note": "Needs Perplexity API key"},
    {"provider": "perplexity", "model": "sonar-pro", "name": "Sonar Pro", "free": False, "note": "Needs Perplexity API key"},
    # --- Custom OpenAI-compatible endpoint (configure in .env) ---
    {"provider": "custom", "model": "custom", "name": "Custom model", "free": False, "note": "Set CUSTOM_BASE_URL + CUSTOM_MODEL in .env"},
    # --- Ollama local models (no key; needs Ollama running on this machine) ---
    {"provider": "ollama", "model": "llama3.2", "name": "Llama 3.2 (local)", "free": True, "note": "Needs Ollama running locally", "local": True},
    {"provider": "ollama", "model": "qwen2.5-coder", "name": "Qwen2.5 Coder (local)", "free": True, "note": "Needs Ollama running locally", "local": True},
]


def resolve_key(db: Session, provider: str) -> str | None:
    """API key lookup: .env first, then the key saved from Settings page."""
    key = env_key(provider)
    if key:
        return key
    row = db.get(ApiKeySetting, provider)
    if row and row.api_key.strip():
        return row.api_key.strip()
    return None


def get_provider(db: Session, provider_id: str) -> BaseProvider:
    cls = PROVIDER_CLASSES.get(provider_id)
    if cls is None:
        raise ValueError(f"Unknown provider: {provider_id}")
    return cls(api_key=resolve_key(db, provider_id))


def catalog_with_status(db: Session) -> list[dict]:
    """Catalog entries enriched with has_key so the UI can show
    'API key needed' honestly instead of faking a response."""
    result = []
    for entry in MODEL_CATALOG:
        provider = get_provider(db, entry["provider"])
        result.append(
            {
                **entry,
                "provider_name": provider.display_name,
                "has_key": provider.has_key,
            }
        )
    return result
