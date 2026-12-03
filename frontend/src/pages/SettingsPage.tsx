/** Settings page: paste your own API keys.
 * Keys are stored only in this app's local backend database.
 */
import { useEffect, useState } from "react";
import { fetchKeyStatus, saveKey, type KeyStatus } from "../lib/api";

const PROVIDER_HELP: Record<string, string> = {
  gemini: "Free key: Google AI Studio → Get API key",
  groq: "Free key: console.groq.com → API Keys",
  openrouter: "Free key: openrouter.ai → Keys",
  anthropic: "Paid key: console.anthropic.com → API Keys",
  openai: "Paid key: platform.openai.com → API keys",
  xai: "Paid key: console.x.ai → API Keys",
  mistral: "Key: console.mistral.ai → API Keys (free tier exists)",
  deepseek: "Key: platform.deepseek.com → API Keys",
  cohere: "Key: dashboard.cohere.com → API Keys",
  perplexity: "Key: perplexity.ai → Settings → API",
  custom: "Any OpenAI-compatible API — also set CUSTOM_BASE_URL + CUSTOM_MODEL in backend/.env",
  ollama: "No key needed — install Ollama and run `ollama serve` on this machine",
};

export default function SettingsPage() {
  const [status, setStatus] = useState<Record<string, KeyStatus>>({});
  const [drafts, setDrafts] = useState<Record<string, string>>({});
  const [savedNote, setSavedNote] = useState<string>("");

  const load = async () => setStatus(await fetchKeyStatus());
  useEffect(() => {
    load().catch(() => setSavedNote("Backend is not reachable. Start it first."));
  }, []);

  const save = async (provider: string) => {
    await saveKey(provider, drafts[provider] ?? "");
    setDrafts((d) => ({ ...d, [provider]: "" }));
    setSavedNote(`${provider} key saved.`);
    await load();
  };

  return (
    <div className="page">
      <h1>Settings — API keys</h1>
      <p>
        Paste your own API keys here. They are stored only in this app's local
        database on your machine and are sent only to that provider's API.
        You can also put them in <code>backend/.env</code> instead.
      </p>
      {savedNote && <p className="note">{savedNote}</p>}
      {Object.entries(status).map(([provider, s]) => (
        <div key={provider} className="settings-row">
          <div className="settings-info">
            <strong>{s.provider_name}</strong>
            <span className="settings-help">{PROVIDER_HELP[provider]}</span>
            <span className={s.has_key ? "key-on" : "key-off"}>
              {s.has_key ? `Key set (${s.masked ?? "••••"})` : "No key — models show 'API key needed'"}
            </span>
          </div>
          <input
            type="password"
            placeholder="Paste API key (empty = clear)"
            value={drafts[provider] ?? ""}
            onChange={(e) => setDrafts((d) => ({ ...d, [provider]: e.target.value }))}
          />
          <button type="button" onClick={() => save(provider)}>
            Save
          </button>
        </div>
      ))}
    </div>
  );
}
