"""Username/password JWT auth with three roles. DEV_MODE (default on) relaxes
enforcement so the static frontend works with no login: reads are always open,
and writes fall back to an anonymous 'dev' admin identity when no token is sent."""
import hashlib
import os
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Header, HTTPException

SECRET = os.environ.get("INTAKE_JWT_SECRET", "dev-secret-change-me")
DEV_MODE = os.environ.get("DEV_MODE", "1") == "1"
TOKEN_TTL_MINUTES = 60
_SALT = "intake-demo-salt"

# Seeded dev users (hashing is salted sha256 — swap for bcrypt before real use).
def _h(pw: str) -> str:
    return hashlib.sha256((_SALT + pw).encode()).hexdigest()

USERS = {
    "admin": {"password_hash": _h("admin123"), "role": "admin", "display_name": "Admin"},
    "alice": {"password_hash": _h("alice123"), "role": "approver", "display_name": "Alice Approver"},
    "bob": {"password_hash": _h("bob123"), "role": "submitter", "display_name": "Bob Submitter"},
}

DEV_IDENTITY = {"username": "dev", "role": "admin", "display_name": "Dev Mode"}


def login(username: str, password: str):
    user = USERS.get(username)
    if user is None or user["password_hash"] != _h(password):
        return None
    payload = {
        "sub": username,
        "role": user["role"],
        "exp": datetime.now(timezone.utc) + timedelta(minutes=TOKEN_TTL_MINUTES),
    }
    token = jwt.encode(payload, SECRET, algorithm="HS256")
    return {"access_token": token, "token_type": "bearer",
            "role": user["role"], "display_name": user["display_name"]}


def _decode(token: str):
    try:
        data = jwt.decode(token, SECRET, algorithms=["HS256"])
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    username = data.get("sub", "")
    user = USERS.get(username)
    if user is None:
        raise HTTPException(status_code=401, detail="Unknown user")
    return {"username": username, "role": user["role"], "display_name": user["display_name"]}


def current_identity(authorization: str = Header(default="")):
    """FastAPI dependency: identity from a Bearer token, or the dev identity in DEV_MODE."""
    if authorization.startswith("Bearer "):
        return _decode(authorization[len("Bearer "):])
    if DEV_MODE:
        return DEV_IDENTITY
    raise HTTPException(status_code=401, detail="Authentication required")


def require_role(identity: dict, roles: tuple):
    if identity["role"] not in roles:
        raise HTTPException(status_code=403, detail=f"Requires role: {' or '.join(roles)}")
