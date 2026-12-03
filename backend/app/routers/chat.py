"""Chat endpoint with SSE streaming.

Flow:
1. Save the user message to SQLite.
2. Load the full conversation history (shared across ALL models,
   so switching model mid-conversation keeps the context).
3. Stream the selected model's reply back as server-sent events.
4. Save the assistant reply with provider+model recorded.

If the provider has no API key, we return a clear error event —
we NEVER fake an AI answer.
"""
import json

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Conversation, Message
from ..providers.base import MissingKeyError, ProviderError
from ..providers.registry import get_provider
from ..schemas import ChatRequest

router = APIRouter(prefix="/api", tags=["chat"])

# The "Aru" persona: a system prompt layered on top of whichever model is
# selected. It is NOT a separate model — the selected provider still
# generates the answer. (Muse itself has no public API to embed here.)
ARU_SYSTEM_PROMPT = (
    "You are Aru, Munjurul's personal AI assistant. "
    "Be warm, direct and genuinely helpful. "
    "Answer in the language the user writes in (Bengali or English). "
    "When teaching, explain what something does, why it exists, and how to use it. "
    "Never pretend to be a different AI product; if asked, say you are Aru "
    "running on the model the user selected."
)


def _sse(event: dict) -> str:
    return f"data: {json.dumps(event, ensure_ascii=False)}\n\n"


@router.post("/chat")
async def chat(req: ChatRequest, db: Session = Depends(get_db)):
    # --- find or create the conversation ---
    if req.conversation_id:
        conversation = db.get(Conversation, req.conversation_id)
        if conversation is None:
            raise HTTPException(404, "Conversation not found")
    else:
        title = req.message.strip()[:60] or "New chat"
        conversation = Conversation(title=title)
        db.add(conversation)
        db.commit()
        db.refresh(conversation)

    # --- save user message ---
    db.add(Message(conversation_id=conversation.id, role="user", content=req.message))
    db.commit()

    # --- build shared history for whichever model is selected ---
    history = (
        db.query(Message)
        .filter(Message.conversation_id == conversation.id)
        .order_by(Message.id)
        .all()
    )
    messages = [{"role": m.role, "content": m.content} for m in history]
    if req.persona == "aru":
        # System prompt is sent to the model but NOT saved to history.
        messages = [{"role": "system", "content": ARU_SYSTEM_PROMPT}, *messages]

    provider = get_provider(db, req.provider)
    conversation_id = conversation.id

    async def event_stream():
        yield _sse({"type": "meta", "conversation_id": conversation_id})
        full_text = ""
        try:
            async for chunk in provider.stream_chat(messages, req.model, req.effort):
                full_text += chunk
                yield _sse({"type": "token", "text": chunk})
        except MissingKeyError as exc:
            yield _sse({"type": "error", "error": "missing_key", "message": str(exc)})
            return
        except ProviderError as exc:
            yield _sse({"type": "error", "error": "provider_error", "message": str(exc)})
            return

        # Save the assistant reply (with its provider/model) on success.
        db.add(
            Message(
                conversation_id=conversation_id,
                role="assistant",
                content=full_text,
                provider=req.provider,
                model=req.model,
            )
        )
        db.commit()
        yield _sse({"type": "done"})

    return StreamingResponse(event_stream(), media_type="text/event-stream")
