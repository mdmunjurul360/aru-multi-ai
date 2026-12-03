/** Aru Multi-AI — app shell.
 * Pages: Chat (main), Compare, Settings, Privacy, Disclaimer.
 * Theme: dark / light toggle, remembered in localStorage.
 */
import { useCallback, useEffect, useState } from "react";
import Composer from "./components/Composer";
import MessageList from "./components/MessageList";
import Sidebar from "./components/Sidebar";
import ComparePage from "./pages/ComparePage";
import DisclaimerPage from "./pages/DisclaimerPage";
import PrivacyPage from "./pages/PrivacyPage";
import SettingsPage from "./pages/SettingsPage";
import {
  deleteConversation,
  fetchConversation,
  fetchConversations,
  fetchModels,
  streamChat,
} from "./lib/api";
import type { Conversation, Effort, Message, ModelInfo } from "./lib/types";

type Page = "chat" | "compare" | "settings" | "privacy" | "disclaimer";

export default function App() {
  const [page, setPage] = useState<Page>("chat");
  const [theme, setTheme] = useState<"dark" | "light">(
    () => (localStorage.getItem("aru-theme") as "dark" | "light") || "dark",
  );
  const [models, setModels] = useState<ModelInfo[]>([]);
  const [selected, setSelected] = useState<ModelInfo | null>(null);
  const [effort, setEffort] = useState<Effort>("medium");
  const [aruPersona, setAruPersona] = useState(false);
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [activeId, setActiveId] = useState<number | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [streamingText, setStreamingText] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string>("");

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    localStorage.setItem("aru-theme", theme);
  }, [theme]);

  const refreshConversations = useCallback(async () => {
    try {
      setConversations(await fetchConversations());
    } catch {
      /* backend may be offline; sidebar just stays empty */
    }
  }, []);

  useEffect(() => {
    fetchModels()
      .then((list) => {
        setModels(list);
        // Default: first free model that already has a key, else first free model.
        const preferred =
          list.find((m) => m.free && m.has_key && !m.local) ??
          list.find((m) => m.free && !m.local) ??
          list[0];
        setSelected(preferred ?? null);
      })
      .catch(() =>
        setError("Backend is not reachable. Start it with: cd backend && python run.py"),
      );
    refreshConversations();
  }, [refreshConversations]);

  const openConversation = async (id: number) => {
    const detail = await fetchConversation(id);
    setActiveId(id);
    setMessages(detail.messages);
    setPage("chat");
  };

  const newChat = () => {
    setActiveId(null);
    setMessages([]);
    setPage("chat");
  };

  const removeConversation = async (id: number) => {
    await deleteConversation(id);
    if (id === activeId) newChat();
    refreshConversations();
  };

  const send = async (text: string) => {
    if (!selected) return;
    setError("");
    setBusy(true);
    // Show the user message immediately.
    const tempUser: Message = {
      id: Date.now(),
      role: "user",
      content: text,
      created_at: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, tempUser]);
    setStreamingText("");

    let conversationId = activeId;
    let full = "";
    try {
      await streamChat({
        conversationId: activeId,
        provider: selected.provider,
        model: selected.model,
        message: text,
        effort,
        persona: aruPersona ? "aru" : null,
        onMeta: (id) => {
          conversationId = id;
          setActiveId(id);
        },
        onToken: (chunk) => {
          full += chunk;
          setStreamingText(full);
        },
      });
      // Reload from DB so ids/order are exact.
      if (conversationId) {
        const detail = await fetchConversation(conversationId);
        setMessages(detail.messages);
      }
      refreshConversations();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong");
      // Keep the user message visible; remove the empty stream bubble.
      if (conversationId) {
        const detail = await fetchConversation(conversationId).catch(() => null);
        if (detail) setMessages(detail.messages);
      }
    } finally {
      setStreamingText("");
      setBusy(false);
    }
  };

  return (
    <div className="app">
      <header className="header">
        <div className="header-left">
          <div className="logo-badge small">A</div>
          <span className="brand">Aru Multi-AI</span>
        </div>
        <nav className="header-nav">
          <button type="button" className={page === "chat" ? "active" : ""} onClick={() => setPage("chat")}>
            Chat
          </button>
          <button type="button" className={page === "compare" ? "active" : ""} onClick={() => setPage("compare")}>
            Compare
          </button>
          <button type="button" className={page === "settings" ? "active" : ""} onClick={() => setPage("settings")}>
            Settings
          </button>
          <button
            type="button"
            className="theme-btn"
            onClick={() => setTheme(theme === "dark" ? "light" : "dark")}
            title="Toggle dark / light mode"
          >
            {theme === "dark" ? "☀ Light" : "☾ Dark"}
          </button>
        </nav>
      </header>

      <main className="main">
        {page === "chat" && (
          <div className="chat-layout">
            <Sidebar
              conversations={conversations}
              activeId={activeId}
              onNew={newChat}
              onOpen={openConversation}
              onDelete={removeConversation}
            />
            <section className="chat-pane">
              {error && <div className="error-banner">{error}</div>}
              <MessageList
                messages={messages}
                streamingText={streamingText}
                streamingModel={busy && selected ? selected.name : null}
              />
              <label className="aru-toggle">
                <input
                  type="checkbox"
                  checked={aruPersona}
                  onChange={(e) => setAruPersona(e.target.checked)}
                />
                Aru persona <span className="aru-note">(your personal assistant style, on the selected model)</span>
              </label>
              <Composer
                models={models}
                selected={selected}
                onSelectModel={setSelected}
                effort={effort}
                onEffortChange={setEffort}
                onSend={send}
                busy={busy}
              />
            </section>
          </div>
        )}
        {page === "compare" && <ComparePage models={models} effort={effort} />}
        {page === "settings" && <SettingsPage />}
        {page === "privacy" && <PrivacyPage />}
        {page === "disclaimer" && <DisclaimerPage />}
      </main>

      <footer className="footer">
        <span>Aru Multi-AI — every AI, one chat.</span>
        <span className="footer-copy">
          © 2026{" "}
          <a href="https://munjurul.vercel.app" target="_blank" rel="noopener">
            Munjurul
          </a>
        </span>
        <span className="footer-links">
          <button type="button" onClick={() => setPage("privacy")}>Privacy Policy</button>
          <button type="button" onClick={() => setPage("disclaimer")}>Disclaimer</button>
        </span>
      </footer>
    </div>
  );
}
