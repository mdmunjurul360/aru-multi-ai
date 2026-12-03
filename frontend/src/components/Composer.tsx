/** Message composer: text box + model pill + effort toggle + send button. */
import { useState } from "react";
import type { Effort, ModelInfo } from "../lib/types";
import ModelDropdown from "./ModelDropdown";

interface Props {
  models: ModelInfo[];
  selected: ModelInfo | null;
  onSelectModel: (m: ModelInfo) => void;
  effort: Effort;
  onEffortChange: (e: Effort) => void;
  onSend: (text: string) => void;
  busy: boolean;
}

const EFFORTS: { value: Effort; label: string }[] = [
  { value: "low", label: "Low" },
  { value: "medium", label: "Medium" },
  { value: "high", label: "High" },
  { value: "max", label: "Max" },
];

export default function Composer({
  models,
  selected,
  onSelectModel,
  effort,
  onEffortChange,
  onSend,
  busy,
}: Props) {
  const [text, setText] = useState("");

  const submit = () => {
    const trimmed = text.trim();
    if (!trimmed || busy) return;
    onSend(trimmed);
    setText("");
  };

  return (
    <div className="composer">
      <textarea
        value={text}
        onChange={(e) => setText(e.target.value)}
        onKeyDown={(e) => {
          if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault();
            submit();
          }
        }}
        placeholder="Message…"
        rows={2}
      />
      <div className="composer-row">
        <ModelDropdown models={models} selected={selected} onSelect={onSelectModel} />
        <div className="effort-toggle" role="group" aria-label="Effort">
          {EFFORTS.map((e) => (
            <button
              key={e.value}
              type="button"
              className={effort === e.value ? "active" : ""}
              onClick={() => onEffortChange(e.value)}
            >
              {e.label}
            </button>
          ))}
        </div>
        <button
          type="button"
          className="send-btn"
          onClick={submit}
          disabled={busy || !text.trim()}
          aria-label="Send"
        >
          ↑
        </button>
      </div>
      <div className="composer-hint">Enter to send, Shift+Enter for a new line</div>
    </div>
  );
}
