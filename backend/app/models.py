"""Database tables.

- Conversation: one chat thread (title + timestamps)
- Message: one user/assistant message inside a conversation.
  Each assistant message records WHICH provider+model produced it,
  so you can switch models mid-conversation and still see who said what.
- ApiKeySetting: API keys saved from the Settings page (local only).
"""
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from .database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), default="New chat")
    created_at = Column(DateTime, default=utcnow)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow)

    messages = relationship(
        "Message", back_populates="conversation", cascade="all, delete-orphan"
    )


class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"), index=True)
    role = Column(String(20))  # "user" or "assistant"
    content = Column(Text)
    provider = Column(String(50), nullable=True)  # e.g. "gemini"
    model = Column(String(120), nullable=True)  # e.g. "gemini-2.5-flash"
    created_at = Column(DateTime, default=utcnow)

    conversation = relationship("Conversation", back_populates="messages")


class ApiKeySetting(Base):
    __tablename__ = "api_key_settings"

    provider = Column(String(50), primary_key=True)
    api_key = Column(Text)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow)
