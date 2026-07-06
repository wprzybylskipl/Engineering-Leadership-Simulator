from __future__ import annotations

import base64
import hashlib
import hmac
import os
import secrets


SESSION_COOKIE_NAME = "els_session"
SESSION_SECRET = os.getenv("ELS_SESSION_SECRET", "development-secret-change-me")


def hash_password(password: str, salt: str | None = None) -> str:
    salt = salt or secrets.token_hex(16)
    derived = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 120_000)
    return f"{salt}${base64.urlsafe_b64encode(derived).decode('ascii')}"


def verify_password(password: str, stored_hash: str) -> bool:
    salt, encoded = stored_hash.split("$", 1)
    return hmac.compare_digest(hash_password(password, salt), stored_hash)


def generate_public_code() -> str:
    return secrets.token_urlsafe(10)


def sign_session_value(user_id: int) -> str:
    payload = str(user_id).encode("utf-8")
    signature = hmac.new(SESSION_SECRET.encode("utf-8"), payload, hashlib.sha256).hexdigest()
    return f"{user_id}:{signature}"


def verify_session_value(value: str) -> int | None:
    try:
        user_id_text, signature = value.split(":", 1)
        expected = hmac.new(SESSION_SECRET.encode("utf-8"), user_id_text.encode("utf-8"), hashlib.sha256).hexdigest()
        if hmac.compare_digest(signature, expected):
            return int(user_id_text)
    except Exception:
        return None
    return None

