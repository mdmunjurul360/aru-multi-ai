/** Grouped model dropdown (by provider), like the reference UI type.
 * Models without an API key stay visible but clearly marked "API key needed".
 */
import { useMemo, useState } from "react";
import type { ModelInfo } from "../lib/types";

interface Props {
  models: ModelInfo[];
  selected: ModelInfo | null;
  onSelect: (model: ModelInfo) => void;
}

export default function ModelDropdown({ models, selected, onSelect }: Props) {
  const [open, setOpen] = useState(false);

  const groups = useMemo(() => {
    const map = new Map<string, ModelInfo[]>();
    for (const m of models) {
      const list = map.get(m.provider_name) ?? [];
      list.push(m);
      map.set(m.provider_name, list);
    }
    return [...map.entries()];
  }, [models]);

  return (
    <div className="dropdown">
      <button
        type="button"
        className="model-pill"
        onClick={() => setOpen((v) => !v)}
        aria-haspopup="listbox"
        aria-expanded={open}
      >
        <span className={`dot ${selected?.has_key ? "dot-on" : "dot-off"}`} />
        {selected ? selected.name : "Select model"}
        <span className="chevron">▾</span>
      </button>

      {open && (
        <div className="dropdown-menu" role="listbox">
          {groups.map(([providerName, items]) => (
            <div key={providerName} className="dropdown-group">
              <div className="dropdown-group-title">{providerName.toUpperCase()}</div>
              {items.map((m) => (
                <button
                  key={`${m.provider}/${m.model}`}
                  type="button"
                  className={`dropdown-item ${
                    selected?.model === m.model && selected?.provider === m.provider
                      ? "active"
                      : ""
                  }`}
                  onClick={() => {
                    onSelect(m);
                    setOpen(false);
                  }}
                >
                  <span className={`dot ${m.has_key ? "dot-on" : "dot-off"}`} />
                  <span className="dropdown-item-name">{m.name}</span>
                  {m.free && <span className="badge badge-free">FREE</span>}
                  {m.local && <span className="badge badge-local">LOCAL</span>}
                  {!m.has_key && <span className="badge badge-key">API key needed</span>}
                  {selected?.model === m.model && selected?.provider === m.provider && (
                    <span className="check">✓</span>
                  )}
                </button>
              ))}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
