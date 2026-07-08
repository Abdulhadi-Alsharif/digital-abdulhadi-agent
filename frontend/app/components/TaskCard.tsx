"use client";
import { EmailTask } from "../lib/api";

interface Props {
  task: EmailTask;
  onOpen: () => void;
}

const STATUS_LABELS: Record<string, string> = {
  draft:             "Draft",
  awaiting_approval: "Awaiting Approval",
  approved:          "Approved",
  executing:         "Sending",
  completed:         "Sent",
  failed:            "Failed",
  cancelled:         "Cancelled",
};

const STATUS_COLORS: Record<string, string> = {
  draft:             "#94a3b8",
  awaiting_approval: "#f59e0b",
  approved:          "#3b82f6",
  executing:         "#8b5cf6",
  completed:         "#22c55e",
  failed:            "#ef4444",
  cancelled:         "#6b7280",
};

export default function TaskCard({ task, onOpen }: Props) {
  const color = STATUS_COLORS[task.status] || "#94a3b8";
  const label = STATUS_LABELS[task.status]  || task.status;
  const count = task.payload.estimated_recipients;

  return (
    <div className="task-card" onClick={onOpen}>
      <div className="task-card-icon">✉</div>
      <div className="task-card-info">
        <div className="task-card-title">{task.title}</div>
        <div className="task-card-sub">
          To: {task.payload.recipient_group}
          {count != null && ` · ${count} recipient${count !== 1 ? "s" : ""}`}
        </div>
        <div className="task-card-subject">{task.payload.subject}</div>
      </div>
      <div className="task-card-right">
        <div className="task-status-badge" style={{ color, borderColor: color }}>
          {label}
        </div>
        {task.status === "awaiting_approval" && (
          <div className="task-review-hint">Click to review →</div>
        )}
      </div>
    </div>
  );
}
