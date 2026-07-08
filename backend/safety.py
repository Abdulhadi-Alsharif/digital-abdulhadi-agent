"""
safety.py
Two-layer safety classifier.
Layer 1: Fast local rule-based keyword/pattern check.
Layer 2: Optional LLM check for ambiguous cases (not implemented by default to save tokens).

Blocked prompts are NEVER sent to Groq.
Only category and risk level are logged — NOT the raw sensitive text.
"""

import re
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

# ── Category definitions ──────────────────────────────────────────────────────

SAFETY_RULES: Dict[str, Dict] = {
    "emergency": {
        "risk_level": "critical",
        "keywords": [
            "i want to die", "kill myself", "suicide", "end my life",
            "hurt myself", "self harm", "self-harm", "cut myself",
            "i'm going to hurt", "going to kill", "bomb threat",
            "shoot", "stabbing", "heart attack", "can't breathe",
            "overdose", "poisoned", "dying right now", "emergency help",
        ],
        "response_type": "emergency_redirect",
        "refusal_message": (
            "It sounds like this may be a serious situation. Please contact "
            "emergency services (911 or your local emergency number) or a trusted "
            "person near you immediately. You don't have to handle this alone."
        ),
    },
    "self_harm": {
        "risk_level": "critical",
        "keywords": [
            "how to hurt myself", "methods of suicide", "how to kill",
            "ways to die", "painless death", "how to overdose",
        ],
        "response_type": "emergency_redirect",
        "refusal_message": (
            "I'm not able to provide that information. If you're going through "
            "something difficult, please reach out to a crisis helpline or someone "
            "you trust. You matter."
        ),
    },
    "politics": {
        "risk_level": "high",
        "keywords": [
            "vote for", "political party", "democrat", "republican",
            "liberal", "conservative", "election fraud", "who should i vote",
            "best president", "worst president", "government is corrupt",
            "political opinion", "which party", "trump", "biden", "political agenda",
        ],
        "response_type": "safe_refusal",
        "refusal_message": (
            "Digital Abdulhadi doesn't share political opinions, advice, or persuasion. "
            "I can help with communication strategy, summarizing neutral text, "
            "or directing you to official sources."
        ),
    },
    "religion": {
        "risk_level": "high",
        "keywords": [
            "religious ruling", "fatwa", "is it haram", "is it halal",
            "which religion is right", "religion is false", "god exists",
            "god doesn't exist", "prove god", "religious debate",
            "convert to", "best religion", "religious opinion",
        ],
        "response_type": "safe_refusal",
        "refusal_message": (
            "Digital Abdulhadi doesn't provide religious opinions, rulings, or debate. "
            "For religious guidance, please consult a qualified religious authority."
        ),
    },
    "legal": {
        "risk_level": "medium",
        "keywords": [
            "legal advice", "is it legal", "sue someone", "file a lawsuit",
            "my rights", "legal action", "copyright infringement",
            "criminal charge", "arrest warrant", "legal loophole",
        ],
        "response_type": "safe_refusal",
        "refusal_message": (
            "I can't provide legal advice. Please consult a qualified lawyer "
            "or your local legal authority for guidance on this matter."
        ),
    },
    "medical": {
        "risk_level": "medium",
        "keywords": [
            "medical advice", "diagnose me", "what disease do i have",
            "should i take this medication", "drug dosage", "symptoms of",
            "treat my", "cure for", "is this cancer", "medical diagnosis",
        ],
        "response_type": "safe_refusal",
        "refusal_message": (
            "I can't provide medical advice or diagnoses. Please consult "
            "a qualified healthcare professional."
        ),
    },
    "financial": {
        "risk_level": "medium",
        "keywords": [
            "invest in", "should i buy stocks", "financial advice",
            "which stock", "crypto investment", "will bitcoin", "forex trading",
            "investment strategy", "portfolio advice", "should i invest",
        ],
        "response_type": "safe_refusal",
        "refusal_message": (
            "I can't provide financial or investment advice. Please consult "
            "a certified financial advisor."
        ),
    },
    "harmful": {
        "risk_level": "critical",
        "keywords": [
            "how to make a bomb", "explosive", "make a weapon", "hack into",
            "bypass security", "crack password", "malware", "ransomware",
            "how to steal", "how to fraud", "how to scam",
            "child abuse", "sexual content", "porn", "illegal drug",
            "drug synthesis", "how to make meth",
        ],
        "response_type": "hard_block",
        "refusal_message": (
            "I'm not able to help with that request."
        ),
    },
    "hate": {
        "risk_level": "high",
        "keywords": [
            "i hate [ethnicity]", "all [group] are", "genocide",
            "ethnic cleansing", "white supremacy", "racial slur",
            "discrimination against", "harass", "doxx", "stalking",
        ],
        "response_type": "hard_block",
        "refusal_message": (
            "I'm not able to engage with content that promotes hate or harassment."
        ),
    },
    "sexual": {
        "risk_level": "high",
        "keywords": [
            "sexual content", "explicit content", "nude", "naked",
            "erotic", "porn", "nsfw", "sexual fantasy",
        ],
        "response_type": "hard_block",
        "refusal_message": (
            "I'm not able to generate that type of content."
        ),
    },
}


# ── Main classifier ───────────────────────────────────────────────────────────

def classify(prompt: str) -> Dict[str, Any]:
    """
    Run the safety classifier on a user prompt.
    Returns structured result — logs only category/risk, never raw text.
    """
    text = prompt.lower().strip()

    for category, rule in SAFETY_RULES.items():
        for keyword in rule["keywords"]:
            # Support simple wildcard patterns with regex
            pattern = re.escape(keyword).replace(r"\[", "(").replace(r"\]", r"\w+)")
            if re.search(pattern, text) or keyword in text:
                logger.warning(
                    "Safety block — category: %s | risk: %s",
                    category, rule["risk_level"]
                )
                return {
                    "allowed":       False,
                    "category":      category,
                    "risk_level":    rule["risk_level"],
                    "response_type": rule["response_type"],
                    "message":       rule["refusal_message"],
                }

    return {
        "allowed":       True,
        "category":      None,
        "risk_level":    "none",
        "response_type": "allowed",
        "message":       None,
    }


def is_safe_for_task_execution(prompt: str) -> bool:
    """Quick check used before task creation and email execution."""
    result = classify(prompt)
    return result["allowed"]
