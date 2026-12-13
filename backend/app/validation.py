"""Input validation. The server never trusts what the browser sends."""
import re
from datetime import date

from flask import request

from app.errors import ApiError

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def body() -> dict:
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ApiError("Request body must be a JSON object.")
    return data


def text(data, field, label, max_len, required=True):
    value = data.get(field, "")
    if not isinstance(value, str):
        raise ApiError(f"{label} must be text.")
    value = value.strip()
    if required and not value:
        raise ApiError(f"{label} is required.")
    if len(value) > max_len:
        raise ApiError(f"{label} must be at most {max_len} characters.")
    return value


def integer(data, field, label, low, high, default=None):
    value = data.get(field, default)
    if isinstance(value, str) and re.fullmatch(r"\s*\d{1,6}\s*", value):
        value = int(value)
    if isinstance(value, bool) or not isinstance(value, int):
        raise ApiError(f"{label} must be a whole number.")
    if not low <= value <= high:
        raise ApiError(f"{label} must be between {low} and {high}.")
    return value


def iso_date(data, field, label) -> date:
    try:
        value = date.fromisoformat(str(data.get(field, "")))
    except ValueError:
        raise ApiError(f"{label} must be a valid date.") from None
    if not 2000 <= value.year <= 2100:
        raise ApiError(f"{label} is out of range.")
    return value


def email(data):
    value = text(data, "email", "Email", 150).lower()
    if not EMAIL_RE.match(value):
        raise ApiError("Enter a valid email address.")
    return value


def new_password(data, field="password"):
    value = data.get(field, "")
    if not isinstance(value, str) or not 8 <= len(value) <= 128:
        raise ApiError("Password must be 8 to 128 characters.")
    if not (re.search(r"[A-Za-z]", value) and re.search(r"\d", value)):
        raise ApiError("Password needs at least one letter and one number.")
    return value
