/** All backend calls live here.
 * Local dev: base URL is "/api" (Vite proxies to :8000).
 * Deployed: set VITE_API_BASE_URL to the backend origin + "/api"
 * (e.g. https://your-backend.up.railway.app/api) at build time. */
import type {
  CompareResult,
  Conversation,
  ConversationDetail,
  Effort,
  ModelInfo,
} from "./types";

const API_BASE: string = import.meta.env.VITE_API_BASE_URL ?? "/api";

export async function fetchModels(): Promise<ModelInfo[]> {
  const res = await fetch(`${API_BASE}/models`);
  if (!res.ok) throw new Error("Could not load models");
  const data = await res.json();
  return data.models;
}

export async function fetchConversations(): Promise<Conversation[]> {
  const res = await fetch(`${API_BASE}/conversations`);
  if (!res.ok) throw new Error("Could not load conversations");
  return res.json();
}

export async function fetchConversation(id: number): Promise<ConversationDetail> {
  const res = await fetch(`${API_BASE}/conversations/${id}`);
  if (!res.ok) throw new Error("Could not load conversation");
  return res.json();
}

export async function deleteConversation(id: number): Promise<void> {
  await fetch(`${API_BASE}/conversations/${id}`, { method: "DELETE" });
}

export interface KeyStatus {
  provider_name: string;
  has_key: boolean;
  masked: string | null;
}

export async function fetchKeyStatus(): Promise<Record<string, KeyStatus>> {
  const res = await fetch(`${API_BASE}/settings/keys`);
  if (!res.ok) throw new Error("Could not load key status");
  return res.json();
}

export async function saveKey(provider: string, apiKey: string): Promise<void> {
  const res = await fetch(`${API_BASE}/settings/keys`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ provider, api_key: apiKey }),
  });
  if (!res.ok) throw new Error("Could not save key");
}

export async function runCompare(
  message: string,
  targets: { provider: string; model: string }[],
  effort: Effort,
): Promise<CompareResult[]> {
  const res = await fetch(`${API_BASE}/compare`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message, targets, effort }),
  });
  if (!res.ok) throw new Error("Compare failed");
  const data = await res.json();
  return data.results;
}

/**
 * Send a chat message and stream the reply (SSE over fetch).
 * onToken is called for every text chunk; onMeta gives the conversation id.
 */
export async function streamChat(params: {
  conversationId: number | null;
  provider: string;
  model: string;
  message: string;
  effort: Effort;
  persona?: string | null;
  onMeta: (conversationId: number) => void;
  onToken: (text: string) => void;
}): Promise<void> {
  const res = await fetch(`${API_BASE}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      conversation_id: params.conversationId,
      provider: params.provider,
      model: params.model,
      message: params.message,
      effort: params.effort,
      persona: params.persona ?? null,
    }),
  });
  if (!res.ok || !res.body) throw new Error("Chat request failed");

  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    const events = buffer.split("\n\n");
    buffer = events.pop() ?? "";
    for (const raw of events) {
      const line = raw.trim();
      if (!line.startsWith("data:")) continue;
      const event = JSON.parse(line.slice(5).trim());
      if (event.type === "meta") params.onMeta(event.conversation_id);
      else if (event.type === "token") params.onToken(event.text);
      else if (event.type === "error") throw new Error(event.message);
    }
  }
}
