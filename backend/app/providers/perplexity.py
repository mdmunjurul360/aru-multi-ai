"""Perplexity provider — OpenAI-compatible API (search-grounded answers)."""
from collections.abc import AsyncIterator

from .base import BaseProvider
from .openai_compatible import stream_openai_compatible


class PerplexityProvider(BaseProvider):
    id = "perplexity"
    display_name = "Perplexity"

    async def stream_chat(
        self, messages: list[dict], model: str, effort: str
    ) -> AsyncIterator[str]:
        key = self.require_key()
        async for chunk in stream_openai_compatible(
            base_url="https://api.perplexity.ai",
            api_key=key,
            messages=messages,
            model=model,
            effort=effort,
            provider_name="Perplexity",
        ):
            yield chunk
