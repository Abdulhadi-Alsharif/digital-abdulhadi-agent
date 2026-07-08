"""
token_manager.py
Manages conversation history trimming, token estimation, and usage statistics.
"""

import os
import logging
from typing import List, Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)

# ── Config from environment ──────────────────────────────────────────────────
MAX_HISTORY_MESSAGES  = int(os.getenv("MAX_HISTORY_MESSAGES",  "8"))
MAX_PROMPT_CHARACTERS = int(os.getenv("MAX_PROMPT_CHARACTERS", "6000"))
ENABLE_SUMMARY        = os.getenv("ENABLE_CONVERSATION_SUMMARY", "false").lower() == "true"
PRODUCTION_MODE       = os.getenv("PRODUCTION_MODE", "false").lower() == "true"

# ── In-memory usage stats ────────────────────────────────────────────────────
_stats = {
    "total_requests":       0,
    "total_input_tokens":   0,
    "total_output_tokens":  0,
    "started_at":           datetime.utcnow().isoformat(),
}


def estimate_tokens(text: str) -> int:
    """Rough token estimate: ~4 characters per token (OpenAI/LLaMA approximation)."""
    return max(1, len(text) // 4)


def trim_history(
    messages: List[Dict[str, str]],
    system_prompt: str,
) -> List[Dict[str, str]]:
    """
    Keep only the most recent messages that fit within character budget.
    Always preserves the most recent user message.
    """
    if not messages:
        return []

    # Start with budget minus system prompt
    budget = MAX_PROMPT_CHARACTERS - len(system_prompt)
    kept: List[Dict[str, str]] = []

    # Walk messages from newest to oldest
    for msg in reversed(messages[-MAX_HISTORY_MESSAGES:]):
        msg_len = len(msg.get("content", ""))
        if budget - msg_len >= 0:
            kept.insert(0, msg)
            budget -= msg_len
        else:
            break  # Stop once we exceed budget

    if not PRODUCTION_MODE:
        logger.info(
            "History trimmed: kept %d/%d messages | budget remaining: %d chars",
            len(kept), len(messages), budget
        )

    return kept


def record_usage(input_text: str, output_text: str) -> Dict[str, int]:
    """Record estimated token usage for a single request."""
    in_tokens  = estimate_tokens(input_text)
    out_tokens = estimate_tokens(output_text)

    _stats["total_requests"]      += 1
    _stats["total_input_tokens"]  += in_tokens
    _stats["total_output_tokens"] += out_tokens

    if not PRODUCTION_MODE:
        logger.info(
            "Request #%d — est. input: %d tokens | output: %d tokens",
            _stats["total_requests"], in_tokens, out_tokens
        )

    return {"input_tokens": in_tokens, "output_tokens": out_tokens}


def get_stats() -> Dict[str, Any]:
    """Return current usage statistics."""
    return {
        **_stats,
        "estimated_total_tokens": (
            _stats["total_input_tokens"] + _stats["total_output_tokens"]
        ),
    }
