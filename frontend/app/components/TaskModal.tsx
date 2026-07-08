"use client";

import { useState } from "react";
import { EmailTask, approveTask, executeTask, cancelTask } from "../lib/api";

interface Props {
  task: EmailTask;
  onUpdate: (task: EmailTask) => void;
  onClose: () => void;
}

export default function TaskModal({ task, onUpdate, onClose }: Props) {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [step, setStep] = useState<"review" | "sending" | "done" | "failed" | "cancelled">(
    task.status === "completed" ? "done"
    : task.status === "cancelled" ? "cancelled"
    : task.status === "failed" ? "failed"
    : "review"
  );

  const recipientCount = task.payload.estimated_recipients ?? "?";

  const handleApproveAndSend = async () => {
    setLoading(true);
    setError("");
    try {
      await approveTask(task.id);
      setStep("sending");
      const result = await executeTask(task.id);
      setStep("done");
      onUpdate({ ...task, status: "completed" });
    } catch (e: unknown) {
      const msg = e instanceof Error ? e.message : "Something went wrong";
      setError(msg);
      setStep("failed");
    } finally {
      setLoading(false);
    }
  };

  const handleCancel = async () => {
    setLoading(true);
    try {
      const updated = await cancelTask(task.id);
      setStep("cancelled");
      onUpdate(updated);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Failed to cancel");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-box" onClick={(e) => e.stopPropagation()}>

        {/* Header */}
        <div className="modal-header">
          <div className="modal-icon">✉</div>
          <div>
            <div className="modal-title">{task.title}</div>
            <div className={`modal-status status-${step}`}>
              {step === "review"    && "⏳ Awaiting Approval"}
              {step === "sending"   && "🔄 Sending…"}
              {step === "done"      && "✅ Sent"}
              {step === "failed"    && "❌ Failed"}
              {step === "cancelled" && "🚫 Cancelled"}
            </div>
          </div>
          <button className="modal-close" onClick={onClose}>✕</button>
        </div>

        {/* Email preview */}
        <div className="modal-section">
          <div className="modal-label">Recipients</div>
          <div className="modal-value recipient-chip">
            👥 {task.payload.recipient_group} — <strong>{recipientCount} recipient{recipientCount !== 1 ? "s" : ""}</strong>
          </div>
        </div>

        <div className="modal-section">
          <div className="modal-label">Subject</div>
          <div className="modal-value">{task.payload.subject}</div>
        </div>

        <div className="modal-section">
          <div className="modal-label">Email Body</div>
          <div className="modal-body-preview">{task.payload.body}</div>
        </div>

        {/* Warning */}
        {step === "review" && (
          <div className="modal-warning">
            ⚠ Sending is irreversible. Please review carefully before confirming.
          </div>
        )}

        {/* Error */}
        {error && <div className="modal-error">⚠ {error}</div>}

        {/* Success */}
        {step === "done" && (
          <div className="modal-success">
            ✅ Email successfully sent to {recipientCount} recipient{recipientCount !== 1 ? "s" : ""}.
          </div>
        )}

        {/* Cancelled */}
        {step === "cancelled" && (
          <div className="modal-cancelled">🚫 Task was cancelled.</div>
        )}

        {/* Sending indicator */}
        {step === "sending" && (
          <div className="modal-sending">
            <div className="sending-dots">
              <span /><span /><span />
            </div>
            Sending emails…
          </div>
        )}

        {/* Actions */}
        {step === "review" && (
          <div className="modal-actions">
            <button
              className="btn-cancel-task"
              onClick={handleCancel}
              disabled={loading}
            >
              Cancel Task
            </button>
            <button
              className="btn-send"
              onClick={handleApproveAndSend}
              disabled={loading}
            >
              {loading ? "Processing…" : `✉ Confirm Send to ${recipientCount}`}
            </button>
          </div>
        )}

        {(step === "done" || step === "cancelled" || step === "failed") && (
          <div className="modal-actions">
            <button className="btn-close-modal" onClick={onClose}>Close</button>
          </div>
        )}
      </div>
    </div>
  );
}
