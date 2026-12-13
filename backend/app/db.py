"""Small MySQL helper. All queries are parameterised (no SQL injection)."""
import pymysql
from flask import current_app, g


def get_db():
    if "db" not in g:
        cfg = current_app.config
        options = {}
        if cfg["DB_SSL_CA"]:
            options["ssl"] = {"ca": cfg["DB_SSL_CA"]}
        g.db = pymysql.connect(
            host=cfg["DB_HOST"], port=cfg["DB_PORT"], user=cfg["DB_USER"],
            password=cfg["DB_PASSWORD"], database=cfg["DB_NAME"], charset="utf8mb4",
            cursorclass=pymysql.cursors.DictCursor, autocommit=False, **options)
    return g.db


def close_db(_exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()          # anything not committed is rolled back


def query(sql, params=()):
    with get_db().cursor() as cursor:
        cursor.execute(sql, params)
        return cursor.fetchall()


def query_one(sql, params=()):
    rows = query(sql, params)
    return rows[0] if rows else None


def execute(sql, params=()):
    """Run INSERT/UPDATE/DELETE and return the new row id. Call commit() after."""
    with get_db().cursor() as cursor:
        cursor.execute(sql, params)
        return cursor.lastrowid


def commit():
    get_db().commit()
