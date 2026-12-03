"""Settings endpoints: save / view (masked) / clear API keys.

Keys saved here go into the local SQLite DB on this machine only.
They are never sent anywhere except to that provider's own API.
GET returns only whether a key exists + its last 4 characters.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import ApiKeySetting
from ..providers.registry import PROVIDER_CLASSES, resolve_key
from ..schemas import KeyUpdate

router = APIRouter(prefix="/api/settings", tags=["settings"])


@router.get("/keys")
def list_keys(db: Session = Depends(get_db)):
    result = {}
    for provider_id, cls in PROVIDER_CLASSES.items():
        if provider_id == "ollama":
            # Ollama is a local server and needs no key at all.
            result[provider_id] = {
                "provider_name": cls.display_name,
                "has_key": True,
                "masked": "local (no key)",
            }
            continue
        key = resolve_key(db, provider_id)
        result[provider_id] = {
            "provider_name": cls.display_name,
            "has_key": bool(key),
            "masked": f"••••{key[-4:]}" if key and len(key) >= 4 else None,
        }
    return result


@router.post("/keys")
def save_key(update: KeyUpdate, db: Session = Depends(get_db)):
    row = db.get(ApiKeySetting, update.provider)
    if row is None:
        row = ApiKeySetting(provider=update.provider, api_key=update.api_key.strip())
        db.add(row)
    else:
        row.api_key = update.api_key.strip()
    db.commit()
    return {"provider": update.provider, "saved": bool(update.api_key.strip())}
