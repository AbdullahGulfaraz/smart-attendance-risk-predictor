"""Login tokens (JWT), the @login_required decorator and a login rate limit."""
import time
from datetime import datetime, timedelta, timezone
from functools import wraps

import jwt
from flask import current_app, g, request

from app.db import query_one
from app.errors import ApiError

MAX_FAILURES, WINDOW_SECONDS = 5, 300
_failures: dict[str, list] = {}


def create_token(user_id: int, password_hash: str) -> str:
    now = datetime.now(timezone.utc)
    payload = {"sub": str(user_id), "iat": now, "pw": password_hash[-12:],
               "exp": now + timedelta(hours=current_app.config["TOKEN_HOURS"])}
    return jwt.encode(payload, current_app.config["SECRET_KEY"], algorithm="HS256")


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        header = request.headers.get("Authorization", "")
        if not header.startswith("Bearer "):
            raise ApiError("Please log in.", 401)
        try:
            payload = jwt.decode(header[7:], current_app.config["SECRET_KEY"], algorithms=["HS256"])
        except jwt.PyJWTError:
            raise ApiError("Your session has expired. Please log in again.", 401) from None
        user = query_one("SELECT * FROM users WHERE id = %s", (int(payload["sub"]),))
        # Changing the password invalidates old tokens
        if user is None or user["password_hash"][-12:] != payload.get("pw"):
            raise ApiError("Please log in again.", 401)
        g.user = user
        return view(*args, **kwargs)
    return wrapped


def check_rate_limit(key: str):
    recent = [t for t in _failures.get(key, []) if time.time() - t < WINDOW_SECONDS]
    _failures[key] = recent
    if len(recent) >= MAX_FAILURES:
        raise ApiError("Too many failed attempts. Try again in a few minutes.", 429)


def record_failure(key: str):
    _failures.setdefault(key, []).append(time.time())


def clear_failures(key: str):
    _failures.pop(key, None)
