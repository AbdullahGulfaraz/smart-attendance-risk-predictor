from flask import Blueprint, g, jsonify
from werkzeug.security import check_password_hash, generate_password_hash

from app import validation as v
from app.db import commit, execute
from app.errors import ApiError
from app.routes.auth import user_json
from app.security import create_token, login_required

bp = Blueprint("profile", __name__)


def _confirm_password(data, field):
    value = data.get(field)
    if not isinstance(value, str) or not check_password_hash(g.user["password_hash"], value):
        raise ApiError("Current password is incorrect.", 403)


@bp.get("/profile")
@login_required
def get_profile():
    return jsonify(user_json(g.user))


@bp.put("/profile")
@login_required
def update_profile():
    data = v.body()
    name = v.text(data, "full_name", "Full name", 100)
    reg_no = v.text(data, "registration_no", "Registration number", 40, required=False)
    execute("UPDATE users SET full_name = %s, registration_no = %s WHERE id = %s",
            (name, reg_no, g.user["id"]))
    commit()
    return jsonify(user_json({**g.user, "full_name": name, "registration_no": reg_no}))


@bp.put("/profile/password")
@login_required
def change_password():
    data = v.body()
    _confirm_password(data, "current_password")
    password_hash = generate_password_hash(v.new_password(data, "new_password"))
    execute("UPDATE users SET password_hash = %s WHERE id = %s", (password_hash, g.user["id"]))
    commit()
    return jsonify(token=create_token(g.user["id"], password_hash))


@bp.delete("/profile")
@login_required
def delete_account():
    """Removes the account and, through cascading keys, all of its data."""
    _confirm_password(v.body(), "password")
    execute("DELETE FROM users WHERE id = %s", (g.user["id"],))
    commit()
    return "", 204
