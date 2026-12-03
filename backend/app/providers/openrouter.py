"""OpenRouter provider (one key, hundreds of models, many free).

OpenRouter is OpenAI-compatible. Free models end with ":free".
"""
from collections.abc import AsyncIterator

from .base import BaseProvider
from .openai_compatible import stream_openai_compatible


class OpenRouterProvider(BaseProvider):
    id = "openrouter"
    display_name = "OpenRouter"

    async def stream_chat(
        self, messages: list[dict], model: str, effort: str
    ) -> AsyncIterator[str]:
        key = self.require_key()
        async for chunk in stream_openai_compatible(
            base_url="https://openrouter.ai/api/v1",
            api_key=key,
            messages=messages,
            model=model,
            effort=effort,
            provider_name="OpenRouter",
            extra_headers={"X-Title": "Aru Multi-AI"},
        ):
            yield chunk
