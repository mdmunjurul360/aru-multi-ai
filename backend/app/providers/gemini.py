"""Google Gemini provider (free API key from Google AI Studio).

Uses the Gemini REST API with server-sent-event streaming:
POST https://generativelanguage.googleapis.com/v1beta/models/{model}:streamGenerateContent?alt=sse
"""
import json
from collections.abc import AsyncIterator

import httpx

from .base import BaseProvider, ProviderError, effort_to_temperature

BASE_URL = "https://generativelanguage.googleapis.com/v1beta"


class GeminiProvider(BaseProvider):
    id = "gemini"
    display_name = "Google Gemini"

    async def stream_chat(
        self, messages: list[dict], model: str, effort: str
    ) -> AsyncIterator[str]:
        key = self.require_key()

        # Gemini uses "contents" with role user/model instead of user/assistant.
        # A system message becomes Gemini's systemInstruction field.
        system_text = "\n".join(
            m["content"] for m in messages if m["role"] == "system"
        )
        contents = [
            {
                "role": "model" if m["role"] == "assistant" else "user",
                "parts": [{"text": m["content"]}],
            }
            for m in messages
            if m["role"] in ("user", "assistant")
        ]
        payload = {
            "contents": contents,
            "generationConfig": {"temperature": effort_to_temperature(effort)},
        }
        if system_text:
            payload["systemInstruction"] = {"parts": [{"text": system_text}]}
        url = f"{BASE_URL}/models/{model}:streamGenerateContent?alt=sse"
        try:
            async with httpx.AsyncClient(timeout=120, trust_env=False) as client:
                async with client.stream(
                    "POST", url, json=payload, headers={"x-goog-api-key": key}
                ) as response:
                    if response.status_code != 200:
                        body = (await response.aread()).decode(errors="ignore")[:500]
                        raise ProviderError(f"Gemini error {response.status_code}: {body}")
                    async for line in response.aiter_lines():
                        if not line.startswith("data:"):
                            continue
                        try:
                            chunk = json.loads(line[5:].strip())
                            parts = chunk["candidates"][0]["content"]["parts"]
                            text = "".join(p.get("text", "") for p in parts)
                        except (json.JSONDecodeError, KeyError, IndexError):
                            continue
                        if text:
                            yield text
        except httpx.HTTPError as exc:
            raise ProviderError(f"Gemini connection failed: {exc}") from exc
