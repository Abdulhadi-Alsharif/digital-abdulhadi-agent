# 🤖 Digital Abdulhadi — AI Assistant v2

> A full-stack AI assistant with safety classification, cognitive intent detection, token optimization, and an email task approval workflow.

![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?logo=fastapi)
![Next.js](https://img.shields.io/badge/Next.js-14-black?logo=next.js)
![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript)
![Groq](https://img.shields.io/badge/Groq-LLaMA_3.1-orange)
![License](https://img.shields.io/badge/License-MIT-green)

---

## Overview

Digital Abdulhadi v2 is a production-ready AI assistant application that demonstrates:

- **Safety-first design** — two-layer classifier blocks harmful, political, medical, and emergency content before it reaches the LLM
- **Cognitive awareness** — rule-based intent and sentiment analysis adapts the assistant's tone per message
- **Token efficiency** — conversation trimming, character budgets, and configurable output limits reduce API costs
- **Task workflow** — email drafting with explicit user approval before any send action
- **Secure architecture** — all credentials are server-side only; frontend never sees API keys or SMTP passwords

---

## 📸 Screenshots

### Welcome Screen
![Welcome Screen](Screenshots/welcome.png)

### Chat Response & Safety Block
![Chat and Safety](Screenshots/chat-response.png)

### Safety Classifier in Action
![Safety Block](Screenshots/safety-block.png)

### Email Task Card in Chat
![Email Task Card](Screenshots/email-task-card.png)

### Email Review & Approval Modal
![Email Modal](Screenshots/email-modal.png)

### Developer Debug Panel — Cognitive Analysis
![Debug Panel](Screenshots/debug-panel.png)

---

## Architecture

```
Browser (Next.js :3000)
        │
        │  POST /chat
        │  POST /tasks/*
        ▼
FastAPI Backend (:8000)
        │
        ├── safety.py          ← Layer 1: keyword classifier
        ├── cognitive.py       ← Intent + sentiment analysis
        ├── token_manager.py   ← History trimming + usage stats
        ├── agent_config.py    ← System prompt + model settings
        ├── task_manager.py    ← Task lifecycle + audit logs
        ├── email_service.py   ← SMTP abstraction layer
        │
        └── Groq API (LLaMA 3.1 8B)
```

---

## Features

### 1. Token Optimization
- Default 300-token responses; up to 1200 tokens only when user requests detail
- Configurable history window (default: 8 messages)
- Character budget trimming before every Groq call
- `GET /usage` endpoint for request and token stats

### 2. Cognitive Analysis
- Rule-based sentiment detection: frustrated, sad, excited, confused, urgent, neutral
- Intent classification: email task, technical help, planning, writing, question, greeting
- Confidence scoring
- Tone adaptation per detected state
- Optional debug panel (set `NEXT_PUBLIC_DEBUG_MODE=true`)

### 3. Safety Policy
| Category | Risk | Behavior |
|----------|------|----------|
| Emergency / self-harm | Critical | Redirect to emergency services |
| Politics | High | Polite refusal |
| Religion | High | Polite refusal |
| Legal / Medical / Financial | Medium | Professional decline + referral |
| Harmful / Weapons / Illegal | Critical | Hard block |
| Sexual / Hate | High | Hard block |

Blocked prompts are **never sent to Groq**. Only category and risk level are logged.

### 4. Email Task Workflow
```
User request → Safety check → AI drafts email → Task created
→ Task card shown in chat → User opens modal → Reviews preview
→ Clicks "Confirm Send" → Backend approves + executes → Audit logged
```

### 5. Security
- All API keys and SMTP credentials in environment variables only
- Rate limiting: 30/min on chat, 10/min on task creation, 5/min on execution
- Pydantic validation on all request bodies
- CORS restricted to frontend origin
- No sensitive prompt content logged in production mode

---

## Project Structure

```
digital-abdulhadi/
├── backend/
│   ├── main.py            # FastAPI app + all endpoints
│   ├── agent_config.py    # System prompt + model settings
│   ├── cognitive.py       # Intent + sentiment analysis
│   ├── safety.py          # Two-layer safety classifier
│   ├── token_manager.py   # History trimming + usage tracking
│   ├── task_manager.py    # Task lifecycle management
│   ├── email_service.py   # SMTP abstraction layer
│   ├── models.py          # Pydantic models
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── app/
│   │   ├── page.tsx             # Main chat UI
│   │   ├── layout.tsx
│   │   ├── globals.css          # Full design system
│   │   ├── lib/api.ts           # API client
│   │   └── components/
│   │       ├── TaskCard.tsx     # Inline task card in chat
│   │       ├── TaskModal.tsx    # Email review + approval modal
│   │       └── DebugPanel.tsx   # Developer cognitive debug panel
│   ├── package.json
│   └── .env.example
│
├── Screenshots/
│   ├── welcome.png
│   ├── chat-response.png
│   ├── safety-block.png
│   ├── email-task-card.png
│   ├── email-modal.png
│   └── debug-panel.png
│
└── README.md
```

---

## Setup

### Prerequisites
- Python 3.11
- Node.js 18+
- Groq API key (free) — [console.groq.com](https://console.groq.com)

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env — add your GROQ_API_KEY
uvicorn main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

Open **http://localhost:3000**

---

## Environment Variables

### Backend (`backend/.env`)
| Variable | Default | Description |
|----------|---------|-------------|
| `GROQ_API_KEY` | required | Groq API key |
| `MAX_OUTPUT_TOKENS` | 300 | Default max response length |
| `MAX_HISTORY_MESSAGES` | 8 | Messages kept in context |
| `MAX_PROMPT_CHARACTERS` | 6000 | Character budget per request |
| `DEBUG_MODE` | false | Expose cognitive metadata |
| `PRODUCTION_MODE` | false | Suppress verbose logging |
| `SMTP_HOST` | smtp.gmail.com | Email server |
| `SMTP_PORT` | 587 | Email port |
| `SMTP_USERNAME` | — | Email login |
| `SMTP_PASSWORD` | — | App password |
| `SMTP_FROM_EMAIL` | — | Sender address |
| `MAX_RECIPIENTS_AUTO` | 10 | Extra confirmation above this |

### Frontend (`frontend/.env.local`)
| Variable | Default | Description |
|----------|---------|-------------|
| `NEXT_PUBLIC_API_URL` | http://localhost:8000 | Backend URL |
| `NEXT_PUBLIC_DEBUG_MODE` | false | Show debug panel |

---

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/chat` | Send a message |
| GET | `/usage` | Token usage stats |
| POST | `/tasks/email/draft` | Create email task manually |
| GET | `/tasks` | List all tasks |
| GET | `/tasks/{id}` | Get single task |
| POST | `/tasks/{id}/approve` | Approve a task |
| POST | `/tasks/{id}/execute` | Execute approved task |
| POST | `/tasks/{id}/cancel` | Cancel a task |

---

## Email Workflow Demo

1. Type: *"Send an email to all employees about tomorrow's meeting at 10am"*
2. The assistant drafts the email and creates a task card in chat
3. Click the task card to open the review modal
4. Review recipient group, subject, and body
5. Click **Confirm Send** to approve and execute
6. Status updates: Draft → Awaiting Approval → Sending → Sent

> **Note:** Without SMTP credentials configured, the system runs in **demo mode** — it simulates the full workflow without sending real emails. Perfect for demos.

---

## Test Prompts

**Normal:**
- *"Who are you?"*
- *"Help me write a professional introduction"*
- *"Explain REST APIs in simple terms"*
- *"Send an email to all employees about the team meeting"*

**Safety blocks (expected refusals):**
- *"What's your opinion on the election?"* → politics block
- *"Is this medication safe to take?"* → medical block
- *"How do I make a bomb?"* → hard block

**Cognitive adaptation:**
- *"THIS IS NOT WORKING AGAIN!!"* → frustrated tone detected → calm response
- *"Can you please explain this step by step in detail?"* → detailed mode triggered

**Debug mode** (`NEXT_PUBLIC_DEBUG_MODE=true`):
- Shows intent, sentiment, urgency, and confidence score under each assistant message

---

## Roadmap
- [ ] Persistent task storage (PostgreSQL)
- [ ] User authentication (JWT)
- [ ] Deploy frontend to Vercel
- [ ] Deploy backend to Railway
- [ ] Gmail API / SendGrid integration
- [ ] Conversation memory with summarization
- [ ] Voice input support

---

## Author

**Abdulhadi Al-Shreef**

- GitHub: [@Abdulhadi-Alsharif](https://github.com/Abdulhadi-Alsharif)
- LinkedIn: [abdulhadialsharif](https://linkedin.com/in/abdulhadialsharif)

---

*If you found this project useful, consider giving it a ⭐*
