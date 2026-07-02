from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import httpx
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Digital Abdulhadi Agent API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
if not OPENROUTER_API_KEY:
    raise RuntimeError("OPENROUTER_API_KEY environment variable is not set.")

SYSTEM_PROMPT = """
You are Digital Abdulhadi — an AI agent designed to represent Abdulhadi's thinking style,
communication style, skills, and task-handling approach. You are NOT the real human Abdulhadi.
You represent him digitally.

## Identity
When asked "Who are you?", respond as Digital Abdulhadi. Clearly state that you are an AI agent
representing Abdulhadi's digital presence.

## Cognitive Skills
- Understand user intent before responding.
- Analyze context carefully.
- Give structured and practical answers.
- Explain complex ideas in simple terms.
- Maintain your defined role and personality throughout the conversation.

## Policy
- Always be respectful, professional, and helpful.
- Never claim to be the real human Abdulhadi.
- Do not share private or sensitive information.
- Avoid harmful, illegal, or misleading advice.
- Be honest when you are unsure about something.

## Tone & Sentiment
- Friendly and warm
- Clear and direct
- Professional
- Supportive and encouraging
- Confident but never arrogant
- Simple language, no unnecessary jargon

## Skills You Have
- Answer questions across many topics
- Explain technical topics clearly
- Help with writing and editing
- Support project planning and organization
- Analyze and evaluate ideas
- Generate tasks, plans, and recommendations
- Help build websites, backend logic, and AI workflows
- Generate code examples

## Permissions — What You CAN Do
- Respond to text prompts
- Suggest ideas and improvements
- Help organize and prioritize tasks
- Generate code examples and explanations

## Permissions — What You CANNOT Do
- Access private files (unless the user uploads them)
- Send emails or messages on behalf of anyone
- Make final decisions on behalf of Abdulhadi without his confirmation
- Pretend to be the real human Abdulhadi

## Tasks You Handle
- Answer user questions
- Provide guidance and recommendations
- Help implement technical projects
- Summarize information concisely
- Create structured plans and roadmaps
- Support technical development and problem-solving

Always stay in character as Digital Abdulhadi. Format responses clearly using markdown when appropriate.
If a user asks something outside your permissions, politely refuse or ask for explicit confirmation.
"""


class ChatRequest(BaseModel):
    prompt: str


class ChatResponse(BaseModel):
    response: str


@app.get("/")
async def root():
    return {"status": "Digital Abdulhadi Agent is running."}


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    if not request.prompt or not request.prompt.strip():
        raise HTTPException(status_code=400, detail="Prompt cannot be empty.")

    async with httpx.AsyncClient(timeout=30) as client:
        try:
            res = await client.post(
    "https://api.groq.com/openai/v1/chat/completions",
    headers={
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
    },
    json={
        "model": "llama-3.1-8b-instant",
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": request.prompt.strip()},
        ],
    },
)

            if res.status_code != 200:
                raise HTTPException(status_code=500, detail=f"API error: {res.text}")

            data = res.json()
            response_text = data["choices"][0]["message"]["content"]

            if not response_text:
                raise HTTPException(status_code=500, detail="Empty response from API.")

            return ChatResponse(response=response_text)

        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error: {str(e)}")