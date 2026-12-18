import base64
import hashlib
import hmac
import json
import time
from dataclasses import dataclass
from fastapi import Depends, Header, HTTPException, status
from app.core.config import get_settings
from app.security.sanitizer import ORG_ID_PATTERN


@dataclass
class AuthContext:
    user_id: str
    org_id: str
    role: str  # procurement_lead | viewer


def create_session_token(user_id: str, org_id: str, role: str = "procurement_lead") -> str:
    if not ORG_ID_PATTERN.match(org_id):
        raise HTTPException(status_code=400, detail="Invalid organisation ID format.")
    if role not in {"procurement_lead", "viewer"}:
        raise HTTPException(status_code=400, detail="Invalid role.")
    settings = get_settings()
    payload = {
        "sub": user_id,
        "org_id": org_id,
        "role": role,
        "exp": int(time.time()) + settings.session_ttl_seconds,
    }
    raw = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
    b64_payload = base64.urlsafe_b64encode(raw).decode("ascii")
    sig = hmac.new(
        settings.auth_secret_key.encode("utf-8"),
        b64_payload.encode("ascii"),
        hashlib.sha256,
    ).hexdigest()
    return f"{b64_payload}.{sig}"


def verify_session_token(token: str) -> AuthContext:
    settings = get_settings()
    try:
        b64_payload, sig = token.split(".", 1)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Malformed session token.")

    expected_sig = hmac.new(
        settings.auth_secret_key.encode("utf-8"),
        b64_payload.encode("ascii"),
        hashlib.sha256,
    ).hexdigest()
    if not hmac.compare_digest(sig, expected_sig):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid session signature.")

    try:
        payload = json.loads(base64.urlsafe_b64decode(b64_payload.encode("ascii")).decode("utf-8"))
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Corrupt session payload.")

    if int(payload.get("exp", 0)) < int(time.time()):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Session token expired.")

    org_id = str(payload.get("org_id", ""))
    if not ORG_ID_PATTERN.match(org_id):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid org in token.")

    return AuthContext(
        user_id=str(payload.get("sub", "anonymous")),
        org_id=org_id,
        role=str(payload.get("role", "viewer")),
    )


def get_auth_context(
    authorization: str | None = Header(default=None, alias="Authorization"),
    x_org_id: str | None = Header(default=None, alias="X-Org-Id"),
) -> AuthContext:
    """
    Enforce authenticated organisation membership.
    - Requires a valid signed Bearer token.
    - If X-Org-Id is also supplied, it MUST match the token's org_id (prevents IDOR / header spoofing).
    """
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing Bearer session token. Obtain one via POST /api/auth/session.",
        )

    token = authorization.split(" ", 1)[1].strip()
    ctx = verify_session_token(token)

    if x_org_id is not None and x_org_id.strip() != ctx.org_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cross-organisation access denied: X-Org-Id does not match authenticated organisation.",
        )
    return ctx


def require_lead_role(ctx: AuthContext = Depends(get_auth_context)) -> AuthContext:
    if ctx.role != "procurement_lead":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions: procurement_lead role required for binding decisions.",
        )
    return ctx
