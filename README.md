# 🤖 Digital Abdulhadi Agent

> A full-stack AI agent that digitally represents Abdulhadi — built with Next.js, FastAPI, and LLaMA 3.1 via Groq.

![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?logo=fastapi&logoColor=white)
![Next.js](https://img.shields.io/badge/Next.js-14-black?logo=next.js&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript&logoColor=white)
![Groq](https://img.shields.io/badge/Groq-LLaMA_3.1-orange)
![License](https://img.shields.io/badge/License-MIT-green)

---

## 📌 Overview

**Digital Abdulhadi Agent** is a conversational AI application that acts as a digital representative. Users can interact with it through a clean chat interface, and the agent responds based on a defined identity, skill set, communication style, and permission policy.

This project demonstrates a complete **full-stack AI integration** — from a responsive frontend to a secure Python backend that communicates with a large language model (LLM).

---

## ✨ Features

- 💬 **Real-time chat interface** — clean, responsive UI with typing indicators
- 🧠 **Custom AI agent identity** — defined persona, tone, skills, and policies
- 🔒 **Secure API handling** — Groq API key stays server-side only, never exposed to the browser
- 📝 **Markdown rendering** — agent responses support rich formatting, code blocks, and lists
- ⚡ **Fast inference** — powered by Groq's LLaMA 3.1 for low-latency responses
- 🎨 **Modern dark UI** — deep navy design with smooth animations
- 📱 **Fully responsive** — works on desktop and mobile

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                        Browser                          │
│                    localhost:3000                        │
│                                                         │
│   ┌─────────────────────────────────────────────────┐   │
│   │          Next.js Frontend (TypeScript)          │   │
│   │   • Chat UI with message history                │   │
│   │   • React state management                      │   │
│   │   • Markdown rendering                          │   │
│   └────────────────────┬────────────────────────────┘   │
└────────────────────────│────────────────────────────────┘
                         │ HTTP POST /chat
                         ▼
┌─────────────────────────────────────────────────────────┐
│              Python FastAPI Backend                      │
│                    localhost:8000                        │
│                                                         │
│   • Receives user prompt                                │
│   • Injects system prompt (agent identity)              │
│   • Calls Groq API securely                             │
│   • Returns AI response                                 │
└────────────────────────┬────────────────────────────────┘
                         │ HTTPS
                         ▼
┌─────────────────────────────────────────────────────────┐
│                    Groq Cloud API                        │
│              LLaMA 3.1 8B Instant Model                  │
└─────────────────────────────────────────────────────────┘
```

---

## 🛠️ Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Frontend | Next.js 14 + TypeScript | Chat UI and user interaction |
| Styling | CSS Variables + Google Fonts | Custom dark theme design |
| Backend | Python FastAPI | REST API and AI orchestration |
| AI Model | LLaMA 3.1 8B (via Groq) | Natural language generation |
| HTTP Client | httpx | Async API communication |
| Environment | python-dotenv | Secure config management |

---

## 📁 Project Structure

```
digital-abdulhadi-agent/
│
├── backend/                    # Python FastAPI server
│   ├── main.py                 # API endpoints + agent logic
│   ├── requirements.txt        # Python dependencies
│   └── .env.example            # Environment variable template
│
├── frontend/                   # Next.js application
│   ├── app/
│   │   ├── page.tsx            # Main chat interface
│   │   ├── layout.tsx          # Root layout
│   │   └── globals.css         # Design system + styles
│   ├── next.config.js
│   ├── package.json
│   ├── tsconfig.json
│   └── .env.example
│
├── .gitignore
└── README.md
```

---

## 🚀 Getting Started

### Prerequisites

- [Node.js](https://nodejs.org/) v18+
- [Python](https://www.python.org/) 3.11
- [Groq API Key](https://console.groq.com) (free)

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/digital-abdulhadi-agent.git
cd digital-abdulhadi-agent
```

### 2. Backend Setup

```bash
cd backend

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate        # macOS/Linux
venv\Scripts\activate           # Windows

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your Groq API key
```

### 3. Frontend Setup

```bash
cd frontend
npm install
cp .env.example .env.local
```

### 4. Run the Application

**Terminal 1 — Backend:**
```bash
cd backend
source venv/bin/activate
uvicorn main:app --reload --port 8000
```

**Terminal 2 — Frontend:**
```bash
cd frontend
npm run dev
```

Open **http://localhost:3000** in your browser.

---

## 🔌 API Reference

### `POST /chat`

Send a message to the Digital Abdulhadi agent.

**Request:**
```json
{
  "prompt": "Who are you?"
}
```

**Response:**
```json
{
  "response": "I am Digital Abdulhadi, an AI agent designed to represent..."
}
```

**Error Codes:**

| Code | Description |
|------|-------------|
| 400 | Empty or missing prompt |
| 500 | AI API error or empty response |

---

## 🧠 Agent Design

The agent is built around a structured identity system:

| Dimension | Description |
|-----------|-------------|
| **Identity** | Digital representative of Abdulhadi |
| **Tone** | Friendly, professional, clear, confident |
| **Skills** | Technical explanation, writing, planning, code generation |
| **Permissions** | Respond to prompts, suggest ideas, generate code |
| **Restrictions** | Cannot impersonate the real person or access private data |

---

## 🔐 Security

- The AI API key is stored as an **environment variable** — never hardcoded
- API calls are made **server-side only** — the key is never sent to the browser
- CORS is configured to **only allow requests from the frontend** origin
- Input validation rejects **empty or malformed prompts**

---

## 📸 Screenshots

### Welcome Screen
![Welcome Screen](screenshots/chat-welcome.png)

### Agent Response
![Agent Response](screenshots/chat-response.png)
> Chat interface showing the agent responding to "Who are you?"

*The UI features a dark navy theme, animated typing indicators, markdown-rendered responses, and a suggestion chip system for quick prompts.*

---

## 🗺️ Roadmap

- [ ] Add conversation memory (multi-turn context)
- [ ] Deploy frontend to Vercel
- [ ] Deploy backend to Railway or Render
- [ ] Add user authentication
- [ ] Support file uploads for document analysis
- [ ] Add voice input/output

---

## 📄 License

This project is licensed under the MIT License.

---

## 👤 Author

**Abdulhadi-AlSharif**

Built as a personal AI project to explore full-stack development with modern LLMs.

- GitHub: [@Abdulhadi-Alsharif](https://github.com/Abdulhadi-Alsharif)
- LinkedIn: [abdulhadialsharif](https://linkedin.com/in/abdulhadialsharif)

---

*If you found this project interesting, consider giving it a ⭐ on GitHub!*
