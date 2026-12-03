# Code Explanation — Aru Multi-AI

প্রতিটা অংশের জন্য: **কি** (কী করে) / **কেন** (কেন আছে) / **কিভাবে** (কীভাবে কাজ করে)।

---

## 1. পুরো system-টা এক নজরে

- **কি:** একটা website যেখানে একটাই chat window, কিন্তু ভিতরে অনেক AI model। Model বদলালেও conversation একই থাকে।
- **কেন:** প্রতিটা AI-এর আলাদা site-এ যাওয়া ঝামেলা; এক জায়গায় সব থাকলে কাজ সহজ, আর কোন AI ভালো উত্তর দেয় সেটা compare করা যায়।
- **কিভাবে:** Frontend (React) শুধু দেখায় আর পাঠায়; Backend (FastAPI) আসল কাজ করে — history save করা, সঠিক provider-কে ডাকা, উত্তর stream করে ফেরত পাঠানো। API key কখনো browser-এ যায় না, backend-এই থাকে।

## 2. Backend — `backend/app/main.py`

- **কি:** FastAPI app-এর শুরু। সব router (chat, conversations, models, settings, compare) এখানে জোড়া লাগানো হয়।
- **কেন:** একটা entry point থাকলে `python run.py` দিলেই পুরো server চালু হয়।
- **কিভাবে:** `app.include_router(...)` দিয়ে প্রতিটা router যোগ হয়; CORS চালু করা আছে যাতে frontend (:5173) backend (:8000)-কে ডাকতে পারে; startup-এ `init_db()` table বানিয়ে দেয়।

## 3. Database — `database.py` + `models.py`

- **কি:** SQLite database-এ ৩টা table: `conversations`, `messages`, `api_key_settings`।
- **কেন:** Chat history হারিয়ে গেলে চলবে না; আবার কোন message কোন model দিয়েছে সেটাও জানা দরকার। API key Settings page থেকে save করার জায়গাও লাগবে।
- **কিভাবে:** SQLAlchemy দিয়ে table define করা। `Message`-এ `provider` আর `model` column আছে — তাই model switch করলেও প্রতিটা উত্তরের পাশে model-এর নাম দেখায়। পরে PostgreSQL নিতে চাইলে শুধু `.env`-তে `DATABASE_URL` বদলালেই হবে, code বদলাতে হবে না।

## 4. Provider adapter — `providers/base.py` + প্রতিটা provider file

- **কি:** প্রতিটা AI provider-এর জন্য ছোট একটা class, সবার একই interface: `stream_chat(messages, model, effort)`।
- **কেন:** Gemini, Claude, Groq — প্রতিটার API format আলাদা। Adapter pattern থাকলে বাকি code-কে এসব জানতে হয় না; নতুন provider যোগ করা মানে একটা নতুন file।
- **কিভাবে:** `base.py`-তে abstract class; `gemini.py` Gemini-র নিজস্ব format ব্যবহার করে; `anthropic.py` Claude-এর Messages API; Groq/OpenRouter/OpenAI/xAI/Mistral/DeepSeek/Perplexity/Ollama/Custom সবাই OpenAI-compatible, তাই তারা `openai_compatible.py`-র shared helper ব্যবহার করে — শুধু base URL আলাদা। Cohere-র format আলাদা বলে ওর নিজের file আছে।

## 5. Registry + Model catalog — `providers/registry.py`

- **কি:** কোন কোন model UI-তে দেখাবে তার list (`MODEL_CATALOG`), আর provider id থেকে সঠিক class খুঁজে দেওয়া।
- **কেন:** Dropdown-এর list এক জায়গা থেকে আসলে নতুন model যোগ করা এক লাইনের কাজ।
- **কিভাবে:** প্রতিটা entry-তে provider, model id, নাম, free কিনা। `catalog_with_status()` প্রতিটার সাথে `has_key` যোগ করে দেয় — key না থাকলে UI সৎভাবে "API key needed" দেখায়, ভুয়া উত্তর বানায় না। Key খোঁজার order: আগে `.env`, তারপর Settings page-এ save করা key (database)।

## 6. Chat endpoint — `routers/chat.py` (সবচেয়ে গুরুত্বপূর্ণ)

- **কি:** Message নেয়, history সহ selected model-কে পাঠায়, উত্তর টুকরো টুকরো (streaming) ফেরত পাঠায়।
- **কেন:** Streaming না থাকলে পুরো উত্তর আসা পর্যন্ত অপেক্ষা করতে হতো; আর history shared না থাকলে model বদলালে context হারিয়ে যেত।
- **কিভাবে:** (১) User message database-এ save; (২) ওই conversation-এর সব message লোড করে একটা list বানানো — এটাই shared history; (৩) Aru persona on থাকলে সামনে একটা system prompt যোগ হয় (database-এ save হয় না); (৪) provider-এর `stream_chat` থেকে chunk আসে আর SSE (`data: {...}`) আকারে browser-এ যায়; (৫) শেষ হলে পুরো উত্তর provider+model সহ save হয়। Key না থাকলে error event যায় — "API key needed"।

## 7. Aru persona

- **কি:** একটা toggle — on করলে যেকোনো model-এর উপর তোমার personal assistant-এর style (system prompt) বসে।
- **কেন:** তুমি Muse-কেও চেয়েছিলে, কিন্তু Muse-এর কোনো public API নেই যেটা নিজের site-এ বসানো যায়। অন্য model-কে "Muse" বলে চালানো ভুয়া হতো, তাই করা হয়নি। তার বদলে তোমার নিজের agent **Aru**-র persona দেওয়া হয়েছে।
- **কিভাবে:** Frontend `persona: "aru"` পাঠায়; backend `ARU_SYSTEM_PROMPT` সামনে যোগ করে। Gemini-তে এটা `systemInstruction`, Claude-এ `system` field, বাকিদের কাছে সাধারণ system message হিসেবে যায়।

## 8. Compare mode — `routers/compare.py`

- **কি:** একই prompt একসাথে অনেক model-কে পাঠিয়ে পাশাপাশি উত্তর দেখায়।
- **কেন:** কোন AI কোন কাজে ভালো, সেটা চোখে দেখে বোঝা যায়।
- **কিভাবে:** `asyncio.gather` দিয়ে সব model-কে parallel ডাকা হয়; যার key নেই সে "API key needed" ফেরত দেয়। Compare-এর উত্তর history-তে save হয় না।

## 9. Settings — `routers/settings.py`

- **কি:** Website থেকেই API key paste করে save করা যায়।
- **কেন:** `.env` file edit করা সবার জন্য সহজ না; আবার key কখনো chat-এ বা GitHub-এ যাওয়া উচিত না।
- **কিভাবে:** Key local SQLite-তে save হয়; GET করলে শুধু শেষ ৪ অক্ষর দেখায় (masked)। Key শুধু ওই provider-এর API-তেই পাঠানো হয়, আর কোথাও না।

## 10. Frontend — `frontend/src/`

- **কি:** React + TypeScript দিয়ে বানানো UI: header/footer, sidebar-এ history, মাঝখানে chat, নিচে composer।
- **কেন:** Backend আলাদা রাখলে UI বদলানো সহজ, আর API key browser-এ থাকে না বলে নিরাপদ।
- **কিভাবে:**
  - `App.tsx` — পুরো shell: page switching (Chat/Compare/Settings/Privacy/Disclaimer), dark/light theme (`localStorage`-এ মনে থাকে), chat state।
  - `components/ModelDropdown.tsx` — provider অনুযায়ী grouped dropdown; free badge, "API key needed" badge, Ollama-র জন্য LOCAL badge।
  - `components/Composer.tsx` — message box + model pill + effort toggle (Low/Medium/High/Max) + send button। Effort backend-এ temperature-এ map হয় (বেশি effort = বেশি focused উত্তর)।
  - `components/MessageList.tsx` — message গুলো দেখায়; streaming-এর সময় blinking cursor।
  - `lib/api.ts` — সব backend call এক জায়গায়; `streamChat` fetch দিয়ে SSE পড়ে টুকরো টুকরো UI-তে দেয়।
  - `index.css` — CSS variable দিয়ে theme; `data-theme="dark/light"` বদলালেই পুরো রং বদলে যায়।

## 11. Ollama slot

- **কি:** Local model চালানোর জায়গা — key লাগে না, কিন্তু Ollama install + running থাকতে হবে।
- **কেন:** তুমি এখন laptop-এর pressure-এর জন্য local চালাবে না, কিন্তু ভবিষ্যতে চাইলে slot তৈরি থাকুক।
- **কিভাবে:** Ollama-র OpenAI-compatible API (`127.0.0.1:11434/v1`) ডাকা হয়; না চললে পরিষ্কার error আসে — "Ollama is not reachable… `ollama serve` চালাও"।

## 12. নিরাপত্তার নিয়ম (মনে রেখো)

- আসল API key কখনো code-এ লিখবে না, chat-এ পাঠাবে না, GitHub-এ তুলবে না। `.env` আর database `.gitignore`-এ আছে।
- Key ছাড়া কোনো model-ই ভুয়া উত্তর দেবে না — এটা ইচ্ছা করেই এমন করা।
- এই app-এ login system নেই; নিজের machine-এর বাইরে public করলে আগে authentication যোগ করতে হবে।
