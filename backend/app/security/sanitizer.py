import re
from fastapi import HTTPException

INJECTION_PATTERNS = [
    r"(?i)ignore\s+(all\s+)?(previous|prior|above)\s+instructions?",
    r"(?i)disregard\s+(all\s+)?(previous|prior|system)\s+(instructions?|prompts?)",
    r"(?i)system\s*:\s*",
    r"(?i)assistant\s*:\s*",
    r"(?i)you\s+are\s+now\s+",
    r"(?i)override\s+(system|safety|policy)",
    r"(?i)execute\s+(command|shell|tool|approve|merge)",
    r"(?i)<\s*/?\s*(system|instruction|prompt|tool_call)\s*>",
]

SECRET_PATTERNS = [
    (r"(gsk_[A-Za-z0-9]{16,})", "[REDACTED_GROQ_KEY]"),
    (r"(hsk_[A-Za-z0-9_]{16,})", "[REDACTED_HINDSIGHT_KEY]"),
    (r"(ghp_[A-Za-z0-9]{16,})", "[REDACTED_GITHUB_PAT]"),
    (r"(github_pat_[A-Za-z0-9_]{16,})", "[REDACTED_GITHUB_PAT]"),
    (r"(sk-[A-Za-z0-9\-_]{16,})", "[REDACTED_API_KEY]"),
    (r"(Bearer\s+[A-Za-z0-9\.\-_]{16,})", "Bearer [REDACTED]"),
    (r"(-----BEGIN\s+[A-Z ]*PRIVATE\s+KEY-----)", "[REDACTED_PRIVATE_KEY]"),
]

ALLOWED_CODE_EXTENSIONS = {".py", ".ts", ".tsx", ".js", ".jsx", ".diff", ".patch", ".json", ".md", ".txt"}
ORG_ID_PATTERN = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9\-_]{2,63}$")


def sanitize_untrusted_text(text: str, max_length: int = 6000) -> tuple[str, list[str]]:
    """
    Sanitize untrusted code, PR comments, issue descriptions, or retrieved memories
    against prompt injection and secret leakage.
    """
    if not text:
        return "", []

    flags: list[str] = []
    cleaned = redact_secrets(text[:max_length])
    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, cleaned):
            flags.append(f"stripped_pattern:{pattern[:28]}")
            cleaned = re.sub(pattern, "[FILTERED_UNTRUSTED_DIRECTIVE]", cleaned)

    cleaned = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", cleaned)
    return cleaned.strip(), flags


def redact_secrets(text: str) -> str:
    result = text
    for pattern, replacement in SECRET_PATTERNS:
        result = re.sub(pattern, replacement, result)
    return result


def validate_code_upload(filename: str | None, size_bytes: int, max_bytes: int) -> str:
    if not filename:
        raise HTTPException(status_code=400, detail="Filename is required.")
    lower = filename.lower()
    ext = next((e for e in ALLOWED_CODE_EXTENSIONS if lower.endswith(e)), "")
    if not ext:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type. Allowed: .py, .ts, .tsx, .js, .diff, .patch, .json, .md, .txt.",
        )
    if size_bytes <= 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    if size_bytes > max_bytes:
        raise HTTPException(status_code=413, detail="Uploaded file exceeds maximum allowed size.")
    return ext
