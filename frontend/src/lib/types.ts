/** Shared TypeScript types for the API. */

export interface ModelInfo {
  provider: string;
  provider_name: string;
  model: string;
  name: string;
  free: boolean;
  note: string;
  has_key: boolean;
  local?: boolean;
}

export interface Message {
  id: number;
  role: "user" | "assistant";
  content: string;
  provider?: string | null;
  model?: string | null;
  created_at: string;
}

export interface Conversation {
  id: number;
  title: string;
  created_at: string;
  updated_at: string;
}

export interface ConversationDetail extends Conversation {
  messages: Message[];
}

export type Effort = "low" | "medium" | "high" | "max";

export interface CompareResult {
  provider: string;
  model: string;
  ok: boolean;
  text?: string;
  error?: string;
  message?: string;
}
