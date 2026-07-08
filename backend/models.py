"""
models.py
All Pydantic models for request/response validation.
"""

from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


# ── Chat ─────────────────────────────────────────────────────────────────────

class Message(BaseModel):
    role: str       # "user" or "assistant"
    content: str

class ChatRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=4000)
    history: List[Message] = []

class ChatResponse(BaseModel):
    response: str
    cognitive_meta: Optional[Dict[str, Any]] = None   # only in debug mode


# ── Task ─────────────────────────────────────────────────────────────────────

class TaskStatus(str, Enum):
    DRAFT             = "draft"
    AWAITING_APPROVAL = "awaiting_approval"
    APPROVED          = "approved"
    EXECUTING         = "executing"
    COMPLETED         = "completed"
    FAILED            = "failed"
    CANCELLED         = "cancelled"


class TaskType(str, Enum):
    EMAIL = "email"


class TaskModel(BaseModel):
    id:                 str
    type:               TaskType
    title:              str
    requested_by:       str = "user"
    status:             TaskStatus
    payload:            Dict[str, Any]
    created_at:         datetime
    updated_at:         datetime
    approval_timestamp: Optional[datetime] = None
    execution_result:   Optional[str]      = None
    audit_log:          List[str]          = []


# ── Email task ────────────────────────────────────────────────────────────────

class EmailDraftRequest(BaseModel):
    recipient_group: str = Field(..., min_length=1, max_length=100)
    subject:         str = Field(..., min_length=1, max_length=200)
    body:            str = Field(..., min_length=1, max_length=5000)
    title:           str = Field(..., min_length=1, max_length=200)


class TaskApproveRequest(BaseModel):
    confirmed: bool = True


# ── Usage stats ───────────────────────────────────────────────────────────────

class UsageStats(BaseModel):
    total_requests:         int
    total_input_tokens:     int
    total_output_tokens:    int
    estimated_total_tokens: int
    started_at:             str
