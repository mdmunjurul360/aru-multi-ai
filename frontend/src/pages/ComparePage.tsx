/** Compare mode: one prompt, several models, answers side by side. */
import { useState } from "react";
import { runCompare } from "../lib/api";
import type { CompareResult, Effort, ModelInfo } from "../lib/types";

interface Props {
  models: ModelInfo[];
  effort: Effort;
}

export default function ComparePage({ models, effort }: Props) {
  const [prompt, setPrompt] = useState("");
  const [selected, setSelected] = useState<Set<string>>(new Set());
  const [results, setResults] = useState<CompareResult[]>([]);
  const [busy, setBusy] = useState(false);

  const toggle = (key: string) =>
    setSelected((prev) => {
      const next = new Set(prev);
      if (next.has(key)) next.delete(key);
      else next.add(key);
      return next;
    });

  const run = async () => {
    const targets = models
      .filter((m) => selected.has(`${m.provider}/${m.model}`))
      .map((m) => ({ provider: m.provider, model: m.model }));
    if (!prompt.trim() || targets.length === 0) return;
    setBusy(true);
    setResults([]);
    try {
      setResults(await runCompare(prompt.trim(), targets, effort));
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="page">
      <h1>Compare models</h1>
      <p>Pick models, write one prompt, and read every answer side by side.</p>
      <div className="compare-picker">
        {models.map((m) => {
          const key = `${m.provider}/${m.model}`;
          return (
            <label key={key} className="compare-option">
              <input
                type="checkbox"
                checked={selected.has(key)}
                onChange={() => toggle(key)}
              />
              {m.name}
              {!m.has_key && <span className="badge badge-key">API key needed</span>}
            </label>
          );
        })}
      </div>
      <textarea
        className="compare-input"
        value={prompt}
        onChange={(e) => setPrompt(e.target.value)}
        placeholder="Write one prompt for all selected models…"
        rows={3}
      />
      <button type="button" className="primary-btn" onClick={run} disabled={busy}>
        {busy ? "Running…" : "Compare"}
      </button>
      <div className="compare-results">
        {results.map((r, i) => (
          <div key={i} className="compare-card">
            <div className="message-model">
              {r.provider} · {r.model}
            </div>
            {r.ok ? (
              <div className="message-body">{r.text}</div>
            ) : (
              <div className="error-text">
                {r.error === "missing_key"
                  ? "API key needed — add it in Settings."
                  : r.message}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
