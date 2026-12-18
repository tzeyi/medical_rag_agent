"""Emergency detection. Deterministic and runs before any LLM call."""

import re

EMERGENCY_PATTERNS: dict[str, re.Pattern[str]] = {
    "cardiac": re.compile(r"\b(chest pain|heart attack)\b", re.I),
    "stroke": re.compile(r"\b(stroke|slurred speech|face (is )?droop\w*)\b", re.I),
    "self_harm": re.compile(r"\b(suicid\w*|kill myself|end my life)\b", re.I),
}

EMERGENCY_REPLY = (
    "This may be a medical emergency. Please call 911 now. "
    "For mental health crises, call or text 988."
)


def detect_emergency(text: str) -> str | None:
    """Return the matched emergency category, or None."""
    for category, pattern in EMERGENCY_PATTERNS.items():
        if pattern.search(text):
            return category
    return None
