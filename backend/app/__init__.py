"""Flask application factory."""
from pathlib import Path

import pymysql
from flask import Flask, jsonify, send_from_directory
from werkzeug.exceptions import HTTPException

from app.config import Config
from app.db import close_db
from app.errors import ApiError

FRONTEND_DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"


def create_app(overrides: dict | None = None) -> Flask:
    app = Flask(__name__, static_folder=None)
    app.config.from_object(Config)
    app.config.update(overrides or {})
    app.json.sort_keys = False
    app.teardown_appcontext(close_db)

    from app.routes import attendance, auth, courses, profile, reports, semesters
    for module in (auth, profile, semesters, courses, attendance, reports):
        app.register_blueprint(module.bp, url_prefix="/api")

    @app.errorhandler(ApiError)
    def api_error(error):
        return jsonify(error=error.message), error.status

    @app.errorhandler(pymysql.err.IntegrityError)
    def integrity_error(_error):
        return jsonify(error="That record already exists."), 409

    @app.errorhandler(pymysql.err.MySQLError)
    def database_error(error):
        app.logger.error("Database error: %s", error)
        return jsonify(error="Database problem. Check that MySQL is running in XAMPP "
                             "and that database/schema.sql has been imported."), 503

    @app.errorhandler(HTTPException)
    def http_error(error):
        return jsonify(error=error.description), error.code

    @app.after_request
    def security_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        return response

    # Serve the built React app (frontend/dist) so one server is enough.
    @app.get("/", defaults={"path": ""})
    @app.get("/<path:path>")
    def frontend(path):
        if path.startswith("api/"):
            raise ApiError("Unknown API endpoint.", 404)
        if path and (FRONTEND_DIST / path).is_file():
            return send_from_directory(FRONTEND_DIST, path)
        if (FRONTEND_DIST / "index.html").is_file():
            return send_from_directory(FRONTEND_DIST, "index.html")
        return jsonify(message="API is running. Start the frontend with 'npm run dev'.")

    return app
