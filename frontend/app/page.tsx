"use client";

import { useState, useRef, useEffect, KeyboardEvent } from "react";
import ReactMarkdown from "react-markdown";
import { sendMessage, Message, EmailTask, CognitiveMeta } from "./lib/api";
import TaskCard from "./components/TaskCard";
import TaskModal from "./components/TaskModal";
import DebugPanel from "./components/DebugPanel";

const DEBUG_MODE = process.env.NEXT_PUBLIC_DEBUG_MODE === "true";

interface ChatMessage {
  role: "user" | "assistant";
  content: string;
  cognitive_meta?: CognitiveMeta | null;
  task?: EmailTask | null;
}

const SUGGESTIONS = [
  "Who are you?",
  "What can you do?",
  "Help me plan a project",
  "Send an email to all employees",
];

export default function Home() {
  const [messages,     setMessages]     = useState<ChatMessage[]>([]);
  const [input,        setInput]        = useState("");
  const [loading,      setLoading]      = useState(false);
  const [error,        setError]        = useState("");
  const [activeTask,   setActiveTask]   = useState<EmailTask | null>(null);
  const [taskMap,      setTaskMap]      = useState<Record<string, EmailTask>>({});
  const [detailMode,   setDetailMode]   = useState(false);
  const bottomRef    = useRef<HTMLDivElement>(null);
  const textareaRef  = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = "auto";
      textareaRef.current.style.height = `${textareaRef.current.scrollHeight}px`;
    }
  }, [input]);

  const handleSend = async (promptText?: string) => {
    const text = (promptText ?? input).trim();
    if (!text || loading) return;

    setError("");
    setInput("");

    const userMsg: ChatMessage = { role: "user", content: text };
    setMessages((prev) => [...prev, userMsg]);
    setLoading(true);

    // Build history for context (exclude task/meta fields)
    const history: Message[] = messages.map((m) => ({
      role:    m.role,
      content: m.content,
    }));

    // If detail mode is on, prepend instruction
    const finalPrompt = detailMode
      ? `Please give a detailed explanation: ${text}`
      : text;

    try {
      const data = await sendMessage(finalPrompt, history);
      const task = data.cognitive_meta?.task as EmailTask | null | undefined;

      // Store task in map for updates
      if (task) {
        setTaskMap((prev) => ({ ...prev, [task.id]: task }));
      }

      const assistantMsg: ChatMessage = {
        role:           "assistant",
        content:        data.response,
        cognitive_meta: data.cognitive_meta,
        task:           task ?? null,
      };
      setMessages((prev) => [...prev, assistantMsg]);
    } catch (e: unknown) {
      const msg = e instanceof Error ? e.message : "Something went wrong.";
      setError(msg);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleTaskUpdate = (updated: EmailTask) => {
    setTaskMap((prev) => ({ ...prev, [updated.id]: updated }));
    setMessages((prev) =>
      prev.map((m) =>
        m.task?.id === updated.id ? { ...m, task: updated } : m
      )
    );
  };

  return (
    <div className="app-wrapper">

      {/* Header */}
      <header className="app-header">
        <div className="header-avatar">DA</div>
        <div className="header-text">
          <div className="header-title">Digital Abdulhadi</div>
          <div className="header-subtitle">AI-powered assistant · v2</div>
        </div>
        <div className="header-controls">
          <button
            className={`toggle-btn ${detailMode ? "active" : ""}`}
            onClick={() => setDetailMode(!detailMode)}
            title="Toggle detailed responses"
          >
            {detailMode ? "📄 Detailed" : "⚡ Concise"}
          </button>
          <div className="status-dot" />
        </div>
      </header>

      {/* Chat area */}
      <div className="chat-area">
        {messages.length === 0 && !loading && (
          <div className="empty-state">
            <div className="empty-icon">✦</div>
            <div className="empty-title">Hello, I'm Digital Abdulhadi</div>
            <div className="empty-desc">
              Your AI assistant for writing, planning, technical help, and more.
              I can also draft and send emails — just ask!
            </div>
            <div className="suggestion-chips">
              {SUGGESTIONS.map((s) => (
                <button key={s} className="chip" onClick={() => handleSend(s)}>
                  {s}
                </button>
              ))}
            </div>
          </div>
        )}

        {messages.map((msg, i) => {
          const liveTask = msg.task ? (taskMap[msg.task.id] ?? msg.task) : null;

          return (
            <div key={i} className={`message-row ${msg.role}`}>
              <div className={`msg-avatar ${msg.role === "assistant" ? "agent-av" : "user-av"}`}>
                {msg.role === "assistant" ? "DA" : "U"}
              </div>
              <div className={`bubble ${msg.role}`}>
                <div className="bubble-label">
                  {msg.role === "assistant" ? "Digital Abdulhadi" : "You"}
                </div>

                {msg.role === "assistant" ? (
                  <ReactMarkdown>{msg.content}</ReactMarkdown>
                ) : (
                  <span>{msg.content}</span>
                )}

                {/* Task card */}
                {liveTask && (
                  <TaskCard
                    task={liveTask}
                    onOpen={() => setActiveTask(liveTask)}
                  />
                )}

                {/* Debug panel */}
                {DEBUG_MODE && msg.cognitive_meta && !msg.cognitive_meta.task && (
                  <DebugPanel meta={msg.cognitive_meta} />
                )}
              </div>
            </div>
          );
        })}

        {/* Typing indicator */}
        {loading && (
          <div className="typing-row">
            <div className="msg-avatar agent-av">DA</div>
            <div className="typing-indicator">
              <div className="typing-dot" />
              <div className="typing-dot" />
              <div className="typing-dot" />
            </div>
          </div>
        )}

        {error && <div className="error-msg">⚠ {error}</div>}
        <div ref={bottomRef} />
      </div>

      {/* Input area */}
      <div className="input-area">
        <div className="input-form">
          <textarea
            ref={textareaRef}
            className="chat-input"
            placeholder="Ask Digital Abdulhadi anything…"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            rows={1}
            disabled={loading}
          />
          <button
            className="send-btn"
            onClick={() => handleSend()}
            disabled={loading || !input.trim()}
            aria-label="Send message"
          >
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
              <path d="M22 2L11 13" />
              <path d="M22 2L15 22L11 13L2 9L22 2Z" />
            </svg>
          </button>
        </div>
        <div className="input-hint">Enter to send · Shift+Enter for new line</div>
      </div>

      {/* Task approval modal */}
      {activeTask && (
        <TaskModal
          task={taskMap[activeTask.id] ?? activeTask}
          onUpdate={handleTaskUpdate}
          onClose={() => setActiveTask(null)}
        />
      )}
    </div>
  );
}
