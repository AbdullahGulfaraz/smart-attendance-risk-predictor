import os
import secrets
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")


def _secret_key() -> str:
    key = os.getenv("SECRET_KEY", "")
    if len(key) < 32 or key.startswith("change-this"):
        # Never sign logins with a publicly known key. Users must log in again
        # after a restart until a real SECRET_KEY is put in .env.
        return secrets.token_hex(32)
    return key


class Config:
    DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
    DB_PORT = int(os.getenv("DB_PORT", "3306"))
    DB_USER = os.getenv("DB_USER", "root")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "")
    DB_NAME = os.getenv("DB_NAME", "smart_attendance")
    DB_SSL_CA = os.getenv("DB_SSL_CA", "")
    SECRET_KEY = _secret_key()
    TOKEN_HOURS = 12
    MAX_CONTENT_LENGTH = 64 * 1024
