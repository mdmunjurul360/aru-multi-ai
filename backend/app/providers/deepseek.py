"""DeepSeek provider — OpenAI-compatible API."""
from collections.abc import AsyncIterator

from .base import BaseProvider
from .openai_compatible import stream_openai_compatible


class DeepSeekProvider(BaseProvider):
    id = "deepseek"
    display_name = "DeepSeek"

    async def stream_chat(
        self, messages: list[dict], model: str, effort: str
    ) -> AsyncIterator[str]:
        key = self.require_key()
        async for chunk in stream_openai_compatible(
            base_url="https://api.deepseek.com/v1",
            api_key=key,
            messages=messages,
            model=model,
            effort=effort,
            provider_name="DeepSeek",
        ):
            yield chunk
