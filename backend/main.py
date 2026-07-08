"""
main.py
Digital Abdulhadi AI Assistant — FastAPI Backend v2
Endpoints: /chat, /tasks/*, /usage
"""

import os
import json
import logging
import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from dotenv import load_dotenv

import agent_config
import cognitive
import safety
import token_manager
import task_manager
import email_service
from models import (
    ChatRequest, ChatResponse,
    EmailDraftRequest, TaskApproveRequest,
    UsageStats,
)

load_dotenv()

# ── Logging ──────────────────────────────────────────────────────────────────
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

PRODUCTION_MODE = os.getenv("PRODUCTION_MODE", "false").lower() == "true"
DEBUG_MODE      = os.getenv("DEBUG_MODE",      "false").lower() == "true"

# ── API Config ────────────────────────────────────────────────────────────────
GROQ_API_KEY = os.getenv("GROQ_API_KEY") or os.getenv("OPENROUTER_API_KEY")
if not GROQ_API_KEY:
    raise RuntimeError("GROQ_API_KEY environment variable is not set.")

MAX_OUTPUT_TOKENS = int(os.getenv("MAX_OUTPUT_TOKENS", "300"))

# ── App & Rate Limiting ───────────────────────────────────────────────────────
limiter = Limiter(key_func=get_remote_address)
app = FastAPI(title="Digital Abdulhadi AI Assistant API v2")
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Groq API helper ───────────────────────────────────────────────────────────
async def call_groq(
    messages: list,
    max_tokens: int = MAX_OUTPUT_TOKENS,
) -> str:
    """Call Groq API and return the response text."""
    async with httpx.AsyncClient(timeout=30) as client:
        res = await client.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {GROQ_API_KEY}",
                "Content-Type":  "application/json",
            },
            json={
                "model":       agent_config.MODEL_NAME,
                "messages":    messages,
                "max_tokens":  max_tokens,
                "temperature": agent_config.TEMPERATURE,
                "top_p":       agent_config.TOP_P,
            },
        )

    if res.status_code != 200:
        logger.error("Groq API error: %s", res.status_code)
        raise HTTPException(status_code=502, detail="AI provider error. Please try again.")

    data = res.json()
    content = data["choices"][0]["message"]["content"]
    if not content:
        raise HTTPException(status_code=502, detail="Empty response from AI provider.")
    return content


# ── Routes ────────────────────────────────────────────────────────────────────

@app.get("/")
async def root():
    return {"status": "Digital Abdulhadi AI Assistant v2 is running."}


@app.post("/chat", response_model=ChatResponse)
@limiter.limit("30/minute")
async def chat(request: Request, body: ChatRequest):
    prompt = body.prompt.strip()

    # 1. Safety check
    safety_result = safety.classify(prompt)
    if not safety_result["allowed"]:
        return ChatResponse(
            response=safety_result["message"],
            cognitive_meta={"blocked": True, "category": safety_result["category"]} if DEBUG_MODE else None,
        )

    # 2. Cognitive analysis
    cog = cognitive.analyze(prompt)
    if not PRODUCTION_MODE and DEBUG_MODE:
        logger.info("Cognitive: %s", cog)

    # 3. Check if this is an email task request
    is_email_request = cog["intent"] == "email_task"

    # 4. Build system prompt with tone adaptation
    system_prompt = agent_config.build_system_prompt(
        sentiment=cog["sentiment"],
        communication_style=cog["communication_style"],
    )

    # 5. Trim conversation history
    history_messages = [
        {"role": m.role, "content": m.content}
        for m in body.history
    ]
    trimmed_history = token_manager.trim_history(history_messages, system_prompt)

    # 6. Determine max tokens
    max_tokens = (
        agent_config.DETAIL_MAX_TOKENS
        if agent_config.wants_detailed_response(prompt)
        else MAX_OUTPUT_TOKENS
    )

    # 7. Build message list for Groq
    messages = (
        [{"role": "system", "content": system_prompt}]
        + trimmed_history
        + [{"role": "user", "content": prompt}]
    )

    # 8. Call Groq
    response_text = await call_groq(messages, max_tokens=max_tokens)

    # 9. Record usage
    full_input = system_prompt + prompt
    token_manager.record_usage(full_input, response_text)

    # 10. Check if response is an email task JSON
    task_in_response = None
    if is_email_request:
        try:
            # Try to parse JSON from the response
            json_start = response_text.find("{")
            json_end   = response_text.rfind("}") + 1
            if json_start >= 0 and json_end > json_start:
                task_data = json.loads(response_text[json_start:json_end])
                if task_data.get("type") == "email_task":
                    task = task_manager.create_email_task(
                        title=task_data.get("title", "Email Task"),
                        recipient_group=task_data.get("recipient_group", ""),
                        subject=task_data.get("subject", ""),
                        body=task_data.get("body", ""),
                        estimated_recipients=task_data.get("estimated_recipients"),
                    )
                    task_in_response = task.model_dump(mode="json")
                    response_text = (
                        f"I've drafted an email for your review. "
                        f"Please review the details below and confirm to send."
                    )
        except (json.JSONDecodeError, KeyError):
            pass  # Not a task response — treat as normal chat

    return ChatResponse(
        response=response_text,
        cognitive_meta={
            **cog,
            "task": task_in_response,
        } if DEBUG_MODE or task_in_response else (
            {"task": task_in_response} if task_in_response else None
        ),
    )


# ── Task endpoints ────────────────────────────────────────────────────────────

@app.post("/tasks/email/draft")
@limiter.limit("10/minute")
async def draft_email_task(request: Request, body: EmailDraftRequest):
    """Manually create an email task draft."""
    if not safety.is_safe_for_task_execution(body.subject + " " + body.body):
        raise HTTPException(status_code=400, detail="Task content failed safety check.")

    # Verify recipient group exists
    count = email_service.get_recipient_count(body.recipient_group)
    if count == 0:
        available = email_service.list_available_groups()
        raise HTTPException(
            status_code=400,
            detail=f"Unknown recipient group '{body.recipient_group}'. Available: {available}"
        )

    task = task_manager.create_email_task(
        title=body.title,
        recipient_group=body.recipient_group,
        subject=body.subject,
        body=body.body,
        estimated_recipients=count,
    )
    return task.model_dump(mode="json")


@app.get("/tasks")
async def get_all_tasks():
    return [t.model_dump(mode="json") for t in task_manager.list_tasks()]


@app.get("/tasks/{task_id}")
async def get_task(task_id: str):
    task = task_manager.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found.")
    return task.model_dump(mode="json")


@app.post("/tasks/{task_id}/approve")
@limiter.limit("10/minute")
async def approve_task(request: Request, task_id: str, body: TaskApproveRequest):
    if not body.confirmed:
        raise HTTPException(status_code=400, detail="Confirmation required.")
    task = task_manager.approve_task(task_id)
    if not task:
        raise HTTPException(status_code=400, detail="Task not found or cannot be approved.")
    return task.model_dump(mode="json")


@app.post("/tasks/{task_id}/cancel")
async def cancel_task(task_id: str):
    task = task_manager.cancel_task(task_id)
    if not task:
        raise HTTPException(status_code=400, detail="Task not found or already completed.")
    return task.model_dump(mode="json")


@app.post("/tasks/{task_id}/execute")
@limiter.limit("5/minute")
async def execute_task(request: Request, task_id: str):
    """Execute an approved task. Only callable after explicit approval."""
    task = task_manager.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found.")
    if task.status.value != "approved":
        raise HTTPException(
            status_code=400,
            detail=f"Task must be approved before execution. Current status: {task.status}"
        )

    # Extra confirmation for large recipient groups
    payload     = task.payload
    group_count = email_service.get_recipient_count(payload["recipient_group"])
    if group_count > email_service.MAX_RECIPIENTS_WITHOUT_EXTRA_CONFIRM:
        raise HTTPException(
            status_code=400,
            detail=f"Large recipient group ({group_count} recipients). Use /tasks/{task_id}/approve-large to confirm."
        )

    task_manager.mark_executing(task_id)

    try:
        result = email_service.send_email(
            recipient_group=payload["recipient_group"],
            subject=payload["subject"],
            body=payload["body"],
            task_id=task_id,
        )
        task_manager.mark_completed(task_id, str(result))
        return {"status": "completed", "result": result}

    except Exception as e:
        task_manager.mark_failed(task_id, str(e))
        raise HTTPException(status_code=500, detail=f"Execution failed: {str(e)}")


# ── Usage stats ───────────────────────────────────────────────────────────────

@app.get("/usage", response_model=UsageStats)
async def get_usage():
    return token_manager.get_stats()
