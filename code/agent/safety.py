"""Secret redaction for logs and traces (minimal copy of hackathon-starter/agent/safety.py).

Only the redaction part is kept: run_log.py passes every event line through
redact_secrets() so API keys, tokens and card-like numbers never reach disk.
"""
from __future__ import annotations

import re

_SECRET_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9_\-]{16,}"),
    re.compile(r"sk-ant-[A-Za-z0-9_\-]{16,}"),
    re.compile(r"c[s]k-[A-Za-z0-9_\-]{16,}"),         # Cerebras (written so the file holds no literal key prefix)
    re.compile(r"\b(?:\d[ -]?){13,19}\b"),            # card-like numbers
    re.compile(r"(?i)(api[_-]?key|token|password)\s*[:=]\s*\S+"),
]


def redact_secrets(text: str) -> str:
    for pat in _SECRET_PATTERNS:
        text = pat.sub("[REDACTED]", text)
    return text


redact = redact_secrets
