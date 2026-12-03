"""Generic custom endpoint provider.

For ANY OpenAI-compatible API not listed separately. Configure in .env:
    CUSTOM_BASE_URL=https://example.com/v1
    CUSTOM_API_KEY=...
    CUSTOM_MODEL=model-name

The catalog entry uses model id "custom"; at call time it is replaced
with CUSTOM_MODEL from .env.
"""
import os
from collections.abc import AsyncIterator

from .base import BaseProvider, ProviderError
from .openai_compatible import stream_openai_compatible


class CustomProvider(BaseProvider):
    id = "custom"
    display_name = "Custom endpoint"

    async def stream_chat(
        self, messages: list[dict], model: str, effort: str
    ) -> AsyncIterator[str]:
        key = self.require_key()
        base_url = os.getenv("CUSTOM_BASE_URL", "").strip().rstrip("/")
        if not base_url:
            raise ProviderError(
                "Custom endpoint is not configured. Set CUSTOM_BASE_URL in backend/.env."
            )
        real_model = os.getenv("CUSTOM_MODEL", "").strip() or model
        async for chunk in stream_openai_compatible(
            base_url=base_url,
            api_key=key,
            messages=messages,
            model=real_model,
            effort=effort,
            provider_name="Custom endpoint",
        ):
            yield chunk
