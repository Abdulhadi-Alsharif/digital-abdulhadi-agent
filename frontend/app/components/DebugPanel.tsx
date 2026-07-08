"use client";
import { CognitiveMeta } from "../lib/api";

interface Props {
  meta: CognitiveMeta;
}

export default function DebugPanel({ meta }: Props) {
  const fields = [
    { label: "Intent",      value: meta.intent },
    { label: "Sentiment",   value: meta.sentiment },
    { label: "Urgency",     value: meta.urgency },
    { label: "Style",       value: meta.communication_style },
    { label: "Confidence",  value: meta.confidence != null ? `${(meta.confidence * 100).toFixed(0)}%` : undefined },
    { label: "Blocked",     value: meta.blocked ? `Yes (${meta.category})` : undefined },
  ].filter((f) => f.value != null);

  return (
    <div className="debug-panel">
      <div className="debug-title">🔍 Debug — Cognitive Analysis</div>
      <div className="debug-fields">
        {fields.map((f) => (
          <div key={f.label} className="debug-field">
            <span className="debug-label">{f.label}</span>
            <span className="debug-value">{f.value}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
