"""Aru Multi-AI backend entry point.

Run:  uvicorn app.main:app --reload --port 8000   (from backend/)
"""
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import init_db
from .routers import chat, compare, conversations, models_router, settings

app = FastAPI(title="Aru Multi-AI", version="1.0.0")

# Local dev (Vite on :5173) + the deployed Vercel frontend.
# Add more origins via FRONTEND_ORIGINS (comma-separated) when deploying.
_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "https://aru-multi-ai.vercel.app",
]
_origins += [o.strip() for o in os.environ.get("FRONTEND_ORIGINS", "").split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(models_router.router)
app.include_router(chat.router)
app.include_router(conversations.router)
app.include_router(settings.router)
app.include_router(compare.router)


@app.on_event("startup")
def on_startup():
    init_db()
