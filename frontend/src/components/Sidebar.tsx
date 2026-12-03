/** Left sidebar: conversation history. */
import type { Conversation } from "../lib/types";

interface Props {
  conversations: Conversation[];
  activeId: number | null;
  onNew: () => void;
  onOpen: (id: number) => void;
  onDelete: (id: number) => void;
}

export default function Sidebar({ conversations, activeId, onNew, onOpen, onDelete }: Props) {
  return (
    <aside className="sidebar">
      <button type="button" className="new-chat-btn" onClick={onNew}>
        + New chat
      </button>
      <div className="sidebar-list">
        {conversations.length === 0 && (
          <p className="sidebar-empty">No conversations yet. Start a new chat.</p>
        )}
        {conversations.map((c) => (
          <div key={c.id} className={`sidebar-item ${c.id === activeId ? "active" : ""}`}>
            <button type="button" className="sidebar-title" onClick={() => onOpen(c.id)}>
              {c.title}
            </button>
            <button
              type="button"
              className="sidebar-delete"
              title="Delete conversation"
              onClick={() => onDelete(c.id)}
            >
              ×
            </button>
          </div>
        ))}
      </div>
    </aside>
  );
}
