"""Remove secrets from text before it leaves the cluster."""
import re

MASK = "[REDACTED]"

# Patterns that are secrets no matter where they appear
PATTERNS = [
    # Private keys (-----BEGIN ... PRIVATE KEY----- ... -----END ...)
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----", re.S),
    # JWT tokens (three base64 parts separated by dots, starting with eyJ)
    re.compile(r"eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"),
    # AWS access keys
    re.compile(r"\b(AKIA|ASIA)[A-Z0-9]{16}\b"),
    # Password inside a URL: postgres://user:PASSWORD@host
    re.compile(r"(?<=://)[^/\s:@]+:[^/\s@]+(?=@)"),
]

# "Bearer <token>" → keep the word Bearer, hide the token
BEARER = re.compile(r"(?i)\b(bearer\s+)\S+")

# key=value or key: value when the key LOOKS sensitive
SENSITIVE_KEY_VALUE = re.compile(
    r"(?i)\b([\w.-]*(password|passwd|pwd|secret|token|api[_-]?key|access[_-]?key|credential)[\w.-]*)"
    r"(\s*[:=]\s*)"
    r"(\"[^\"]*\"|'[^']*'|[^\s,;]+)"
)


def redact(text: str) -> str:
    """Return the text with every secret replaced by [REDACTED]."""
    if not text:
        return text
    for pattern in PATTERNS:
        text = pattern.sub(MASK, text)
    text = BEARER.sub(lambda m: m.group(1) + MASK, text)
    # keep the key name (useful for debugging), hide only the value
    text = SENSITIVE_KEY_VALUE.sub(lambda m: m.group(1) + m.group(3) + MASK, text)
    return text