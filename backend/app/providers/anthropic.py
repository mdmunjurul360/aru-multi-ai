"""Anthropic (Claude) provider — activates when the user adds a Claude key.

Claude's Messages API has its own format (not OpenAI-compatible):
POST https://api.anthropic.com/v1/messages with SSE streaming events.
"""
import json
from collections.abc import AsyncIterator

import httpx

from .base import BaseProvider, ProviderError, effort_to_temperature

BASE_URL = "https://api.anthropic.com/v1"


class AnthropicProvider(BaseProvider):
    id = "anthropic"
    display_name = "Anthropic (Claude)"

    async def stream_chat(
        self, messages: list[dict], model: str, effort: str
    ) -> AsyncIterator[str]:
        key = self.require_key()
        # Claude takes the system prompt as a top-level "system" field.
        system_text = "\n".join(
            m["content"] for m in messages if m["role"] == "system"
        )
        payload = {
            "model": model,
            "max_tokens": 4096,
            "temperature": effort_to_temperature(effort),
            "messages": [
                {"role": m["role"], "content": m["content"]}
                for m in messages
                if m["role"] in ("user", "assistant")
            ],
            "stream": True,
        }
        if system_text:
            payload["system"] = system_text
        headers = {
            "x-api-key": key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        }
        try:
            async with httpx.AsyncClient(timeout=120, trust_env=False) as client:
                async with client.stream(
                    "POST", f"{BASE_URL}/messages", json=payload, headers=headers
                ) as response:
                    if response.status_code != 200:
                        body = (await response.aread()).decode(errors="ignore")[:500]
                        raise ProviderError(
                            f"Claude error {response.status_code}: {body}"
                        )
                    async for line in response.aiter_lines():
                        if not line.startswith("data:"):
                            continue
                        try:
                            event = json.loads(line[5:].strip())
                        except json.JSONDecodeError:
                            continue
                        if event.get("type") == "content_block_delta":
                            text = event.get("delta", {}).get("text", "")
                            if text:
                                yield text
        except httpx.HTTPError as exc:
            raise ProviderError(f"Claude connection failed: {exc}") from exc
