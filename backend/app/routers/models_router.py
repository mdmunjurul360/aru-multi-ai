"""Model catalog + health endpoints."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..providers.registry import catalog_with_status

router = APIRouter(prefix="/api", tags=["models"])


@router.get("/health")
def health():
    return {"status": "ok", "app": "Aru Multi-AI"}


@router.get("/models")
def models(db: Session = Depends(get_db)):
    """All models grouped by provider, each with has_key status."""
    return {"models": catalog_with_status(db)}
