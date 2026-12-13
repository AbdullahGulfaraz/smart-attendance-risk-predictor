from flask import Blueprint, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash

from app import validation as v
from app.db import commit, execute, query_one
from app.errors import ApiError
from app.security import check_rate_limit, clear_failures, create_token, record_failure

bp = Blueprint("auth", __name__)


def user_json(user):
    return {"id": user["id"], "full_name": user["full_name"], "email": user["email"],
            "registration_no": user["registration_no"]}


@bp.get("/health")
def health():
    query_one("SELECT COUNT(*) AS n FROM users")
    return jsonify(status="ok")


@bp.post("/auth/register")
def register():
    data = v.body()
    name = v.text(data, "full_name", "Full name", 100)
    mail = v.email(data)
    reg_no = v.text(data, "registration_no", "Registration number", 40, required=False)
    password = v.new_password(data)
    if query_one("SELECT id FROM users WHERE email = %s", (mail,)):
        raise ApiError("An account with this email already exists.", 409)
    password_hash = generate_password_hash(password)
    user_id = execute(
        "INSERT INTO users (full_name, email, registration_no, password_hash) VALUES (%s, %s, %s, %s)",
        (name, mail, reg_no, password_hash))
    commit()
    user = {"id": user_id, "full_name": name, "email": mail, "registration_no": reg_no}
    return jsonify(token=create_token(user_id, password_hash), user=user), 201


@bp.post("/auth/login")
def login():
    data = v.body()
    mail = v.email(data)
    password = data.get("password") if isinstance(data.get("password"), str) else ""
    key = f"{request.remote_addr}|{mail}"
    check_rate_limit(key)
    user = query_one("SELECT * FROM users WHERE email = %s", (mail,))
    if not user or not check_password_hash(user["password_hash"], password):
        record_failure(key)
        raise ApiError("Email or password is incorrect.", 401)
    clear_failures(key)
    return jsonify(token=create_token(user["id"], user["password_hash"]), user=user_json(user))
