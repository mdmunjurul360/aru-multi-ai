"""Request/response shapes (Pydantic schemas) for the API."""
from datetime import datetime

from pydantic import BaseModel


class ChatRequest(BaseModel):
    conversation_id: int | None = None  # None = start a new conversation
    provider: str  # e.g. "gemini"
    model: str  # e.g. "gemini-2.5-flash"
    message: str
    effort: str = "medium"  # low | medium | high | max (mapped per provider)
    persona: str | None = None  # "aru" = Aru assistant persona (system prompt)


class CompareRequest(BaseModel):
    message: str
    targets: list[dict]  # [{"provider": "...", "model": "..."}, ...]
    effort: str = "medium"


class KeyUpdate(BaseModel):
    provider: str
    api_key: str  # empty string clears the saved key


class MessageOut(BaseModel):
    id: int
    role: str
    content: str
    provider: str | None = None
    model: str | None = None
    created_at: datetime

    class Config:
        from_attributes = True


class ConversationOut(BaseModel):
    id: int
    title: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ConversationDetail(ConversationOut):
    messages: list[MessageOut] = []
