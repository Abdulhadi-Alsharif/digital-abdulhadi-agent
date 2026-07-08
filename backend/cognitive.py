"""
cognitive.py
Lightweight rule-based intent and sentiment analysis.
No extra AI calls for most cases — only falls back to LLM when genuinely unclear.

ETHICS NOTES:
- Never claims certainty about emotions.
- Never diagnoses mental health conditions.
- Never stores emotional data permanently without consent.
- Metadata is used only to adapt response tone.
"""

import re
from typing import Dict, Any


# ── Keyword maps ─────────────────────────────────────────────────────────────

FRUSTRATED_SIGNALS = [
    "not working", "doesn't work", "broken", "useless", "terrible", "awful",
    "horrible", "why is this", "waste of time", "i hate", "so annoying",
    "frustrated", "ridiculous", "stupid", "again?!", "still not", "ugh",
    "wtf", "what the hell", "this is bad", "keeps failing", "failed again",
]

SAD_SIGNALS = [
    "i'm sad", "i feel sad", "i am sad", "depressed", "hopeless", "i give up",
    "i can't do this", "i'm lost", "don't know what to do", "feeling down",
    "exhausted", "overwhelmed", "stressed", "i need help", "please help me",
    "i'm struggling", "this is hard",
]

HAPPY_SIGNALS = [
    "awesome", "amazing", "love it", "great", "fantastic", "excellent",
    "perfect", "wonderful", "thank you so much", "this is great", "happy",
    "excited", "can't wait", "yay", "brilliant", "incredible",
]

CONFUSED_SIGNALS = [
    "i don't understand", "confused", "what do you mean", "unclear",
    "can you explain", "what is", "what does", "i'm not sure", "how does",
    "makes no sense", "lost me", "not sure what", "clarify",
]

URGENT_SIGNALS = [
    "urgent", "asap", "immediately", "right now", "emergency", "critical",
    "as soon as possible", "time sensitive", "need this now", "hurry",
    "deadline", "quickly", "fast", "no time",
]

INTENT_MAP = {
    "email_task":       ["send email", "email to", "write an email", "compose email", "draft email", "send a message to"],
    "technical_help":   ["code", "error", "bug", "fix", "how to", "implement", "build", "debug", "function", "api"],
    "planning":         ["plan", "roadmap", "schedule", "organize", "outline", "steps", "strategy"],
    "writing_help":     ["write", "edit", "proofread", "improve", "rewrite", "summarize", "draft"],
    "question":         ["what is", "who is", "when", "where", "why", "how", "explain", "tell me"],
    "task_management":  ["task", "todo", "remind", "track", "list", "prioritize"],
    "greeting":         ["hello", "hi", "hey", "good morning", "good afternoon", "how are you"],
    "general":          [],  # fallback
}


# ── Helpers ──────────────────────────────────────────────────────────────────

def _count_signals(text: str, signals: list) -> int:
    return sum(1 for s in signals if s in text)

def _has_caps_shouting(text: str) -> bool:
    """Detect ALL CAPS words (shouting) — at least 2 uppercase words of length > 2."""
    words = text.split()
    caps_words = [w for w in words if w.isupper() and len(w) > 2]
    return len(caps_words) >= 2

def _has_repeated_punctuation(text: str) -> bool:
    """Detect !! or ?? patterns."""
    return bool(re.search(r'[!?]{2,}', text))


# ── Main analysis function ────────────────────────────────────────────────────

def analyze(prompt: str) -> Dict[str, Any]:
    """
    Analyze user prompt for intent, sentiment, urgency, and communication style.
    Returns structured metadata used internally to adapt response tone.
    
    Confidence scores are approximate — not clinical assessments.
    """
    text = prompt.lower().strip()

    # ── Sentiment detection ──────────────────────────────────────────────────
    frustrated_score = _count_signals(text, FRUSTRATED_SIGNALS)
    if _has_caps_shouting(prompt):
        frustrated_score += 2
    if _has_repeated_punctuation(prompt):
        frustrated_score += 1

    sad_score      = _count_signals(text, SAD_SIGNALS)
    happy_score    = _count_signals(text, HAPPY_SIGNALS)
    confused_score = _count_signals(text, CONFUSED_SIGNALS)
    urgent_score   = _count_signals(text, URGENT_SIGNALS)

    scores = {
        "frustrated": frustrated_score,
        "sad":        sad_score,
        "excited":    happy_score,
        "confused":   confused_score,
        "urgent":     urgent_score,
    }

    top_sentiment = max(scores, key=scores.get)
    top_score     = scores[top_sentiment]
    sentiment     = top_sentiment if top_score > 0 else "neutral"

    # Rough confidence: capped at 0.95
    confidence = min(0.95, 0.4 + (top_score * 0.15)) if top_score > 0 else 0.5

    # ── Urgency ──────────────────────────────────────────────────────────────
    urgency = "high" if urgent_score >= 2 else ("medium" if urgent_score == 1 else "low")
    if sentiment == "urgent":
        urgency = "high"

    # ── Communication style ──────────────────────────────────────────────────
    word_count = len(text.split())
    has_please = "please" in text or "could you" in text or "would you" in text
    is_short   = word_count < 8

    if is_short and not has_please:
        communication_style = "direct"
    elif has_please or word_count > 20:
        communication_style = "professional"
    else:
        communication_style = "casual"

    # ── Intent detection ─────────────────────────────────────────────────────
    detected_intent = "general"
    for intent, keywords in INTENT_MAP.items():
        if any(kw in text for kw in keywords):
            detected_intent = intent
            break

    return {
        "intent":              detected_intent,
        "sentiment":           sentiment,
        "urgency":             urgency,
        "communication_style": communication_style,
        "confidence":          round(confidence, 2),
    }
