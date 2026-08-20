import re
from dataclasses import dataclass


@dataclass(frozen=True)
class RedactionResult:
    text: str
    count: int


PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I), "[REDACTED_EMAIL]"),
    (re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b"), "[REDACTED_IP]"),
    (re.compile(r"(?i)\b(authorization\s*[:=]\s*bearer\s+)[^\s,;]+"), r"\1[REDACTED_TOKEN]"),
    (re.compile(r"(?i)\b(password|passwd|secret|api[_-]?key|token)\s*[:=]\s*[^\s,;]+"), r"\1=[REDACTED_SECRET]"),
)


def redact_sensitive_data(text: str) -> RedactionResult:
    redacted = text
    count = 0
    for pattern, replacement in PATTERNS:
        redacted, replacements = pattern.subn(replacement, redacted)
        count += replacements
    return RedactionResult(text=redacted, count=count)
