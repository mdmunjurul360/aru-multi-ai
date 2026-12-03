"""Shared helper for OpenAI-compatible APIs.

Groq, OpenRouter, OpenAI and xAI (Grok) all speak the same
"POST /chat/completions" format with SSE streaming, so one helper
covers all of them. Only the base URL and headers differ.
"""
import json
from collections.abc import AsyncIterator

import httpx

from .base import ProviderError, effort_to_temperature


async def stream_openai_compatible(
    *,
    base_url: str,
    api_key: str,
    messages: list[dict],
    model: str,
    effort: str,
    extra_headers: dict | None = None,
    provider_name: str = "provider",
) -> AsyncIterator[str]:
    payload = {
        "model": model,
        "messages": messages,
        "temperature": effort_to_temperature(effort),
        "stream": True,
    }
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        **(extra_headers or {}),
    }
    try:
        async with httpx.AsyncClient(timeout=120, trust_env=False) as client:
            async with client.stream(
                "POST", f"{base_url}/chat/completions", json=payload, headers=headers
            ) as response:
                if response.status_code != 200:
                    body = (await response.aread()).decode(errors="ignore")[:500]
                    raise ProviderError(
                        f"{provider_name} error {response.status_code}: {body}"
                    )
                async for line in response.aiter_lines():
                    if not line.startswith("data:"):
                        continue
                    data = line[5:].strip()
                    if data == "[DONE]":
                        break
                    try:
                        chunk = json.loads(data)
                        delta = chunk["choices"][0]["delta"].get("content") or ""
                    except (json.JSONDecodeError, KeyError, IndexError):
                        continue
                    if delta:
                        yield delta
    except httpx.HTTPError as exc:
        raise ProviderError(f"{provider_name} connection failed: {exc}") from exc
