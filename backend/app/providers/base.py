"""Provider adapter base class.

Every AI provider (Gemini, Groq, Claude, ...) is wrapped in a small class
with the SAME interface:

    async def stream_chat(messages, model, effort) -> yields text chunks
    async def chat(messages, model, effort) -> full text (non-streaming)

The rest of the app only talks to this interface, so adding a new provider
means writing one new file here and registering it in registry.py.
"""
from abc import ABC, abstractmethod
from collections.abc import AsyncIterator


class ProviderError(Exception):
    """Raised when a provider call fails (bad key, rate limit, network...)."""


class MissingKeyError(ProviderError):
    """Raised when no API key is configured for the provider."""


class BaseProvider(ABC):
    # Short id used everywhere, e.g. "gemini"
    id: str = ""
    # Human name shown in the UI, e.g. "Google Gemini"
    display_name: str = ""

    def __init__(self, api_key: str | None):
        self.api_key = api_key

    @property
    def has_key(self) -> bool:
        return bool(self.api_key)

    def require_key(self) -> str:
        if not self.api_key:
            raise MissingKeyError(
                f"No API key for {self.display_name}. "
                "Add one in Settings or in backend/.env."
            )
        return self.api_key

    @abstractmethod
    async def stream_chat(
        self, messages: list[dict], model: str, effort: str
    ) -> AsyncIterator[str]:
        """Yield response text chunk by chunk."""
        ...

    async def chat(self, messages: list[dict], model: str, effort: str) -> str:
        """Non-streaming helper built on top of stream_chat."""
        parts: list[str] = []
        async for chunk in self.stream_chat(messages, model, effort):
            parts.append(chunk)
        return "".join(parts)


def effort_to_temperature(effort: str) -> float:
    """Map the UI effort toggle to a temperature value.

    Providers that support a real "thinking effort" parameter use it
    directly; for the others this is a reasonable approximation:
    higher effort = more focused answers.
    """
    return {"low": 0.9, "medium": 0.7, "high": 0.4, "max": 0.2}.get(effort, 0.7)
