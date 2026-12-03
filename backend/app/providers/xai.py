"""xAI (Grok) provider — activates when the user adds an xAI key."""
from collections.abc import AsyncIterator

from .base import BaseProvider
from .openai_compatible import stream_openai_compatible


class XAIProvider(BaseProvider):
    id = "xai"
    display_name = "xAI (Grok)"

    async def stream_chat(
        self, messages: list[dict], model: str, effort: str
    ) -> AsyncIterator[str]:
        key = self.require_key()
        async for chunk in stream_openai_compatible(
            base_url="https://api.x.ai/v1",
            api_key=key,
            messages=messages,
            model=model,
            effort=effort,
            provider_name="xAI",
        ):
            yield chunk
