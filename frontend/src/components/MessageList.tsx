/** Chat message list. Assistant messages show which model produced them. */
import type { Message } from "../lib/types";

interface Props {
  messages: Message[];
  streamingText: string;
  streamingModel: string | null;
}

export default function MessageList({ messages, streamingText, streamingModel }: Props) {
  if (messages.length === 0 && !streamingText) {
    return (
      <div className="empty-state">
        <div className="logo-badge">A</div>
        <h2>Ask anything. Pick any AI.</h2>
        <p>
          One conversation, many models — switch the model any time and the
          conversation continues from the same history.
        </p>
      </div>
    );
  }

  return (
    <div className="messages">
      {messages.map((m) => (
        <div key={m.id} className={`message ${m.role}`}>
          {m.role === "assistant" && m.model && (
            <div className="message-model">{m.model}</div>
          )}
          <div className="message-body">{m.content}</div>
        </div>
      ))}
      {streamingText && (
        <div className="message assistant">
          {streamingModel && <div className="message-model">{streamingModel}</div>}
          <div className="message-body">
            {streamingText}
            <span className="cursor" />
          </div>
        </div>
      )}
    </div>
  );
}
