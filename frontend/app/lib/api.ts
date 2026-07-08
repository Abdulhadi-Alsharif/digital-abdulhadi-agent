/**
 * api.ts
 * Centralized API client for all backend communication.
 */

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface Message {
  role: "user" | "assistant";
  content: string;
}

export interface CognitiveMeta {
  intent?: string;
  sentiment?: string;
  urgency?: string;
  communication_style?: string;
  confidence?: number;
  blocked?: boolean;
  category?: string;
  task?: EmailTask | null;
}

export interface ChatResponse {
  response: string;
  cognitive_meta?: CognitiveMeta | null;
}

export interface EmailTask {
  id: string;
  type: string;
  title: string;
  status: string;
  payload: {
    recipient_group: string;
    subject: string;
    body: string;
    estimated_recipients: number | null;
  };
  created_at: string;
  updated_at: string;
  audit_log: string[];
}

// ── Chat ─────────────────────────────────────────────────────────────────────

export async function sendMessage(
  prompt: string,
  history: Message[]
): Promise<ChatResponse> {
  const res = await fetch(`${API_URL}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ prompt, history }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || `Server error ${res.status}`);
  }
  return res.json();
}

// ── Tasks ─────────────────────────────────────────────────────────────────────

export async function approveTask(taskId: string): Promise<EmailTask> {
  const res = await fetch(`${API_URL}/tasks/${taskId}/approve`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ confirmed: true }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || "Failed to approve task");
  }
  return res.json();
}

export async function executeTask(taskId: string): Promise<{ status: string; result: object }> {
  const res = await fetch(`${API_URL}/tasks/${taskId}/execute`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || "Failed to execute task");
  }
  return res.json();
}

export async function cancelTask(taskId: string): Promise<EmailTask> {
  const res = await fetch(`${API_URL}/tasks/${taskId}/cancel`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || "Failed to cancel task");
  }
  return res.json();
}

export async function getUsageStats() {
  const res = await fetch(`${API_URL}/usage`);
  if (!res.ok) throw new Error("Failed to fetch usage stats");
  return res.json();
}
