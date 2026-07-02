# Digital Abdulhadi Agent

An AI agent that digitally represents Abdulhadi — built with Next.js (frontend), FastAPI (backend), and Google Gemini (AI engine).

---

## Project Structure

```
digital-abdulhadi/
├── backend/
│   ├── main.py              # FastAPI application
│   ├── requirements.txt     # Python dependencies
│   └── .env.example         # Environment variable template
│
└── frontend/
    ├── app/
    │   ├── layout.tsx        # Root layout
    │   ├── page.tsx          # Chat UI page
    │   └── globals.css       # All styles
    ├── next.config.js
    ├── package.json
    ├── tsconfig.json
    └── .env.example
```

---

## Prerequisites

- **Node.js** v18 or higher
- **Python** 3.9 or higher
- A **Gemini API key** (free tier): https://aistudio.google.com/app/apikey

---

## Setup — Backend (FastAPI)

### 1. Navigate to the backend folder
```bash
cd backend
```

### 2. Create a virtual environment
```bash
python -m venv venv
source venv/bin/activate        # macOS / Linux
venv\Scripts\activate           # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Create your `.env` file
```bash
cp .env.example .env
```
Open `.env` and set your key:
```
GEMINI_API_KEY=your_actual_key_here
```

### 5. Start the backend server
```bash
uvicorn main:app --reload --port 8000
```

The API is now running at `http://localhost:8000`.
You can test it at `http://localhost:8000/docs` (Swagger UI).

---

## Setup — Frontend (Next.js)

### 1. Navigate to the frontend folder
```bash
cd frontend
```

### 2. Install Node dependencies
```bash
npm install
```

### 3. Create your `.env.local` file
```bash
cp .env.example .env.local
```
The default value `http://localhost:8000` works if backend runs locally.

### 4. Start the frontend dev server
```bash
npm run dev
```

The app is now running at `http://localhost:3000`.

---

## API Reference

### `POST /chat`
Send a message to the Digital Abdulhadi agent.

**Request body:**
```json
{ "prompt": "Who are you?" }
```

**Response:**
```json
{ "response": "I am Digital Abdulhadi, an AI agent designed to..." }
```

**Error responses:**
- `400` — Empty or missing prompt
- `500` — Gemini API error or empty response

---

## Agent Behavior

| Trigger | Response |
|---------|----------|
| "Who are you?" | Introduces itself as Digital Abdulhadi |
| "What can you do?" | Lists skills, permissions, and tasks |
| Technical question | Provides structured explanation or code |
| Out-of-scope request | Politely declines or asks for confirmation |

---

## Environment Variables

| Variable | Location | Description |
|----------|----------|-------------|
| `GEMINI_API_KEY` | `backend/.env` | Your Google Gemini API key |
| `NEXT_PUBLIC_API_URL` | `frontend/.env.local` | Backend URL (default: `http://localhost:8000`) |

> **Security:** The Gemini API key is only used in the Python backend. It is never exposed to the browser.

---

## Running Both Servers

Open two terminal windows:

**Terminal 1 (backend):**
```bash
cd backend && source venv/bin/activate && uvicorn main:app --reload --port 8000
```

**Terminal 2 (frontend):**
```bash
cd frontend && npm run dev
```

Then open `http://localhost:3000`.

---

## Troubleshooting

**"GEMINI_API_KEY not set" error**
→ Make sure you created `backend/.env` with a valid key.

**CORS error in browser**
→ Confirm the backend is running on port 8000 and `NEXT_PUBLIC_API_URL` is correct.

**"Module not found" errors in frontend**
→ Run `npm install` inside the `frontend/` folder.

**Gemini API quota exceeded**
→ The free tier has per-minute limits. Wait a moment and retry.
