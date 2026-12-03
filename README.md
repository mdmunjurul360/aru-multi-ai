# Aru Multi-AI

**Every AI, one chat.** A personal multi-model chat website: one conversation
window where you can switch between many AI models mid-conversation and keep
the same history. This is the next version of the **Aru AI Assistant** idea.

## Features

- Grouped model dropdown (by provider) with a model pill in the composer
- Switch model mid-conversation — history is shared across all models
- Streaming answers, conversation history saved in SQLite
- Compare mode: one prompt → answers from several models side by side
- Dark mode + light mode
- "Aru" persona toggle (your personal assistant style on any selected model)
- Settings page to paste your own API keys (stored locally only)
- Privacy Policy + Disclaimer pages

## Providers

| Provider | Free? | Where to get the key |
|---|---|---|
| Google Gemini | ✅ Free tier | Google AI Studio → Get API key |
| Groq | ✅ Free tier | console.groq.com → API Keys |
| OpenRouter | ✅ Free models (`:free`) | openrouter.ai → Keys |
| Mistral | Free tier exists | console.mistral.ai → API Keys |
| DeepSeek | Paid (cheap) | platform.deepseek.com → API Keys |
| Cohere | Trial/paid | dashboard.cohere.com → API Keys |
| Perplexity | Paid | perplexity.ai → Settings → API |
| Anthropic Claude | Paid | console.anthropic.com → API Keys |
| OpenAI (ChatGPT) | Paid | platform.openai.com → API keys |
| xAI Grok | Paid | console.x.ai → API Keys |
| Custom endpoint | Depends | Any OpenAI-compatible API (set in `.env`) |
| Ollama | ✅ Free, local | Install Ollama, run `ollama serve`, `ollama pull llama3.2` |

Models without a key are **never faked** — the UI clearly shows
"API key needed" until you add your own key.

### About Muse

Muse (Meta's personal agent) has **no public model API** you can key into
your own website, so Muse itself cannot be embedded here — and no other
model is dishonestly labelled as Muse. Instead this app has an **"Aru"
persona** toggle: a system prompt that gives whichever model you selected
your personal-assistant style. Keep using Muse separately for planning,
teaching, and agent work.

## Tech stack

- **Frontend:** React + TypeScript (Vite), plain CSS with dark/light themes
- **Backend:** Python FastAPI, SQLAlchemy, SQLite (PostgreSQL-ready)
- **Architecture:** one small adapter class per provider
  (`backend/app/providers/`), all behind the same interface

## Setup (VS Code)

### 1. Backend

```bash
cd backend
python -m venv venv
# Windows: venv\Scripts\activate   |   macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
copy .env.example .env        # Windows   (macOS/Linux: cp .env.example .env)
python run.py                 # API at http://127.0.0.1:8000
```

### 2. Frontend (new terminal)

```bash
cd frontend
npm install
npm run dev                   # site at http://localhost:5173
```

### 3. Add API keys

Either paste them in the site's **Settings** page, or fill `backend/.env`.
Start with the free ones: Gemini, Groq, OpenRouter.

> ⚠️ Never commit a real `.env` file or API keys to GitHub.
> `.gitignore` already excludes `.env`, `node_modules`, `venv`, and `*.db`.

## Project structure

```
aru-multi-ai/
├── backend/
│   ├── app/
│   │   ├── main.py            # FastAPI app entry point
│   │   ├── config.py          # settings + API key lookup (.env)
│   │   ├── database.py        # SQLAlchemy / SQLite setup
│   │   ├── models.py          # Conversation, Message, ApiKeySetting tables
│   │   ├── schemas.py         # request/response shapes
│   │   ├── providers/         # one adapter per AI provider + registry/catalog
│   │   └── routers/           # chat (SSE), conversations, models, settings, compare
│   ├── requirements.txt
│   ├── .env.example
│   └── run.py
├── frontend/
│   ├── src/
│   │   ├── App.tsx            # shell: header, footer, pages, theme
│   │   ├── components/        # Sidebar, MessageList, Composer, ModelDropdown
│   │   ├── pages/             # Settings, Compare, Privacy, Disclaimer
│   │   └── lib/               # api.ts (backend calls), types.ts
│   └── package.json
├── README.md
└── Code_Explanation.md        # Bengali step-by-step code explanation
```

## How to add a new model / provider

- **New model of an existing provider:** add one line to `MODEL_CATALOG`
  in `backend/app/providers/registry.py`.
- **New provider:** create `backend/app/providers/<name>.py` implementing
  `stream_chat(...)` (copy `groq.py` if it is OpenAI-compatible), register it
  in `registry.py`, and add its key name in `config.py`.

## Honest limits

- Free tiers have daily/rate limits set by each provider.
- Paid models (Claude, ChatGPT, Grok, etc.) need your own paid API key —
  a ChatGPT/Claude subscription does **not** include API access.
- Ollama models need Ollama installed and running on the same machine,
  and they use your laptop's RAM/CPU.
- This is a personal self-hosted app; there is no user login system.
  Do not expose it publicly without adding authentication.
