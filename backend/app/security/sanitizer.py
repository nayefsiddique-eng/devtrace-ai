import re
from fastapi import Header, HTTPException, status
from app.core.config import get_settings

# Patterns commonly used in prompt injection attacks embedded in vendor documents
INJECTION_PATTERNS = [
    r"(?i)ignore\s+(all\s+)?(previous|prior|above)\s+instructions?",
    r"(?i)disregard\s+(all\s+)?(previous|prior|system)\s+(instructions?|prompts?)",
    r"(?i)system\s*:\s*",
    r"(?i)assistant\s*:\s*",
    r"(?i)you\s+are\s+now\s+",
    r"(?i)override\s+(system|safety|policy)",
    r"(?i)execute\s+(command|shell|tool|approve|payment)",
    r"(?i)<\s*/?\s*(system|instruction|prompt|tool_call)\s*>",
]

SECRET_PATTERNS = [
    (r"(gsk_[A-Za-z0-9]{16,})", "[REDACTED_GROQ_KEY]"),
    (r"(sk-[A-Za-z0-9\-_]{16,})", "[REDACTED_API_KEY]"),
    (r"(Bearer\s+[A-Za-z0-9\.\-_]{16,})", "Bearer [REDACTED]"),
]

ALLOWED_EXTENSIONS = {".pdf", ".csv"}
ORG_ID_PATTERN = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9\-_]{2,63}$")


def sanitize_untrusted_text(text: str, max_length: int = 4000) -> tuple[str, list[str]]:
    """
    Sanitize untrusted vendor text or retrieved memory snippets against prompt injection.
    Returns (cleaned_text, detected_flags).
    """
    if not text:
        return "", []

    flags: list[str] = []
    cleaned = text[:max_length]
    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, cleaned):
            flags.append(f"stripped_pattern:{pattern[:28]}")
            cleaned = re.sub(pattern, "[FILTERED_UNTRUSTED_DIRECTIVE]", cleaned)

    # Remove control characters except standard whitespace
    cleaned = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", cleaned)
    return cleaned.strip(), flags


def redact_secrets(text: str) -> str:
    result = text
    for pattern, replacement in SECRET_PATTERNS:
        result = re.sub(pattern, replacement, result)
    return result


def validate_org_id(x_org_id: str | None = Header(default=None, alias="X-Org-Id")) -> str:
    settings = get_settings()
    org_id = (x_org_id or settings.default_org_id).strip()
    if not ORG_ID_PATTERN.match(org_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid X-Org-Id header format.",
        )
    return org_id


def validate_upload_file(filename: str | None, size_bytes: int) -> str:
    settings = get_settings()
    if not filename:
        raise HTTPException(status_code=400, detail="Filename is required.")
    lower = filename.lower()
    ext = ""
    for allowed in ALLOWED_EXTENSIONS:
        if lower.endswith(allowed):
            ext = allowed
            break
    if not ext:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type. Only .pdf and .csv quotations are permitted.",
        )
    if size_bytes <= 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    if size_bytes > settings.max_upload_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"File exceeds maximum allowed size of {settings.max_upload_size_mb} MB.",
        )
    return ext
