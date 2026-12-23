from __future__ import annotations

import hmac
import os
import hashlib
import secrets
from itsdangerous import BadSignature, URLSafeTimedSerializer
from fastapi import HTTPException, Request

COOKIE_NAME = "luma_castle_session"

def session_max_age_seconds() -> int:
    try:
        value = int(os.getenv("SESSION_MAX_AGE_SECONDS", "43200"))
    except (TypeError, ValueError):
        value = 43200
    return max(900, min(value, 60 * 60 * 24 * 14))


def auth_enabled() -> bool:
    # OWNER_SETUP_KEY remains configured as a recovery/bootstrap guard. The
    # registration endpoint is permanently disabled after the first account.
    return bool(os.getenv("APP_PASSWORD", "").strip() or os.getenv("OWNER_SETUP_KEY", "").strip())


def serializer() -> URLSafeTimedSerializer:
    secret = (os.getenv("APP_SECRET_KEY", "").strip() or os.getenv("APP_PASSWORD", "").strip()
             or os.getenv("OWNER_SETUP_KEY", "local-development-only"))
    return URLSafeTimedSerializer(secret, salt="luma-ops-session")


def verify_password(candidate: str) -> bool:
    expected = os.getenv("APP_PASSWORD", "").strip()
    return bool(expected) and hmac.compare_digest(candidate.encode("utf-8"), expected.encode("utf-8"))


def is_authenticated(request: Request) -> bool:
    if not auth_enabled():
        return True
    token = request.cookies.get(COOKIE_NAME)
    if not token:
        return False
    try:
        payload = serializer().loads(token, max_age=session_max_age_seconds())
        if payload.get("authenticated") is not True:
            return False
        account_id = payload.get("account_id")
        if account_id:
            # Account-backed sessions are versioned so password changes/recovery
            # revoke all previously issued cookies, including copies on other devices.
            from .db import SessionLocal
            from .models import OwnerAccount
            db = SessionLocal()
            try:
                account = db.get(OwnerAccount, account_id)
                return bool(account and int(payload.get("session_version", 0)) == int(account.session_version or 1))
            finally:
                db.close()
        return True
    except (BadSignature, TypeError, AttributeError, ValueError):
        return False


def require_auth(request: Request):
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Sign in to use this private AI workspace.")


def hash_password(password: str) -> str:
    """PBKDF2-HMAC-SHA256 password hash with a fresh 16-byte salt."""
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 310_000)
    return f"pbkdf2_sha256$310000${salt.hex()}${digest.hex()}"


def verify_hashed_password(candidate: str, stored: str) -> bool:
    try:
        algorithm, rounds, salt_hex, digest_hex = stored.split("$", 3)
        if algorithm != "pbkdf2_sha256":
            return False
        rounds_int = int(rounds)
        if rounds_int < 200_000 or rounds_int > 1_000_000:
            return False
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(digest_hex)
        actual = hashlib.pbkdf2_hmac("sha256", candidate.encode("utf-8"), salt, rounds_int)
        return hmac.compare_digest(actual, expected)
    except (ValueError, TypeError):
        return False
