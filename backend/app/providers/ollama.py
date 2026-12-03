"""Ollama provider — local models on the user's own machine.

Ollama exposes an OpenAI-compatible API at http://127.0.0.1:11434/v1
and needs no API key. If Ollama is not installed/running, the call
fails with a clear "not reachable" error (shown honestly in the UI).
Set OLLAMA_BASE_URL in .env if Ollama runs elsewhere.
"""
import os
from collections.abc import AsyncIterator

from .base import BaseProvider, ProviderError
from .openai_compatible import stream_openai_compatible


class OllamaProvider(BaseProvider):
    id = "ollama"
    display_name = "Ollama (local)"

    @property
    def has_key(self) -> bool:
        # Ollama needs no key; "ready" means the slot exists.
        # Reachability is only known when a chat is attempted.
        return True

    async def stream_chat(
        self, messages: list[dict], model: str, effort: str
    ) -> AsyncIterator[str]:
        base_url = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434/v1").rstrip("/")
        try:
            async for chunk in stream_openai_compatible(
                base_url=base_url,
                api_key="ollama",  # Ollama ignores the key value
                messages=messages,
                model=model,
                effort=effort,
                provider_name="Ollama",
            ):
                yield chunk
        except ProviderError as exc:
            raise ProviderError(
                "Ollama is not reachable. Install Ollama, run `ollama serve`, "
                f"and pull the model first (`ollama pull {model}`). Details: {exc}"
            ) from exc
