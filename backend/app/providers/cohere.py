"""Cohere provider — Cohere v2 Chat API.

Cohere's format differs from OpenAI's, so this adapter makes a normal
(non-streaming) request and yields the full answer as one chunk.
The UI still works the same way.
"""
from collections.abc import AsyncIterator

import httpx

from .base import BaseProvider, ProviderError, effort_to_temperature

BASE_URL = "https://api.cohere.com/v2"


class CohereProvider(BaseProvider):
    id = "cohere"
    display_name = "Cohere"

    async def stream_chat(
        self, messages: list[dict], model: str, effort: str
    ) -> AsyncIterator[str]:
        key = self.require_key()
        payload = {
            "model": model,
            "messages": [
                {"role": m["role"], "content": m["content"]}
                for m in messages
                if m["role"] in ("user", "assistant", "system")
            ],
            "temperature": effort_to_temperature(effort),
        }
        try:
            async with httpx.AsyncClient(timeout=120, trust_env=False) as client:
                response = await client.post(
                    f"{BASE_URL}/chat",
                    json=payload,
                    headers={
                        "Authorization": f"Bearer {key}",
                        "Content-Type": "application/json",
                    },
                )
        except httpx.HTTPError as exc:
            raise ProviderError(f"Cohere connection failed: {exc}") from exc

        if response.status_code != 200:
            raise ProviderError(
                f"Cohere error {response.status_code}: {response.text[:500]}"
            )
        data = response.json()
        try:
            parts = data["message"]["content"]
            text = "".join(p.get("text", "") for p in parts)
        except (KeyError, TypeError):
            text = ""
        if text:
            yield text
