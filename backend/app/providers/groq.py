"""Groq provider (free API key from console.groq.com).

Groq's API is OpenAI-compatible, so it reuses the shared helper.
The user's existing Aru AI Assistant already uses Groq.
"""
from collections.abc import AsyncIterator

from .base import BaseProvider
from .openai_compatible import stream_openai_compatible


class GroqProvider(BaseProvider):
    id = "groq"
    display_name = "Groq"

    async def stream_chat(
        self, messages: list[dict], model: str, effort: str
    ) -> AsyncIterator[str]:
        key = self.require_key()
        async for chunk in stream_openai_compatible(
            base_url="https://api.groq.com/openai/v1",
            api_key=key,
            messages=messages,
            model=model,
            effort=effort,
            provider_name="Groq",
        ):
            yield chunk
