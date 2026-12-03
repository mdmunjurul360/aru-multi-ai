"""Compare mode: send ONE prompt to several models, get all answers.

Runs the selected models in parallel (asyncio.gather). Models without
an API key return a clear "API key needed" result instead of a fake answer.
Compare results are not saved to conversation history.
"""
import asyncio

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..providers.base import MissingKeyError, ProviderError
from ..providers.registry import get_provider
from ..schemas import CompareRequest

router = APIRouter(prefix="/api", tags=["compare"])


@router.post("/compare")
async def compare(req: CompareRequest, db: Session = Depends(get_db)):
    messages = [{"role": "user", "content": req.message}]

    async def run_one(target: dict) -> dict:
        provider_id = target.get("provider", "")
        model = target.get("model", "")
        try:
            provider = get_provider(db, provider_id)
            text = await provider.chat(messages, model, req.effort)
            return {"provider": provider_id, "model": model, "ok": True, "text": text}
        except MissingKeyError as exc:
            return {
                "provider": provider_id,
                "model": model,
                "ok": False,
                "error": "missing_key",
                "message": str(exc),
            }
        except (ProviderError, ValueError) as exc:
            return {
                "provider": provider_id,
                "model": model,
                "ok": False,
                "error": "provider_error",
                "message": str(exc),
            }

    results = await asyncio.gather(*(run_one(t) for t in req.targets))
    return {"results": list(results)}
