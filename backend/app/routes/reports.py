import csv
import io
import json

from flask import Blueprint, Response, g, jsonify

from app import services
from app.errors import ApiError
from app.security import login_required
from ml.train_model import OUT

bp = Blueprint("reports", __name__)


def _safe(value):
    """Stop spreadsheet programs from running a cell that starts like a formula."""
    text = "" if value is None else str(value)
    return "'" + text if text.startswith(("=", "+", "-", "@", "\t", "\r")) else text


@bp.get("/semesters/<int:semester_id>/report.csv")
@login_required
def report_csv(semester_id):
    overview = services.semester_overview(services.own_semester(semester_id, g.user["id"]))
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["Course code", "Course name", "Credit hours", "Required %", "Expected classes",
                     "Held", "Absences", "Attendance %", "Can still miss", "Calculated status",
                     "AI prediction"])
    for c in overview["courses"]:
        a = c["attendance"]
        writer.writerow([_safe(x) for x in (
            c["code"], c["name"], c["credit_hours"], c["required_percentage"], a["total_classes"],
            a["classes_held"], a["absences"], a["attendance_percentage"], a["can_miss"],
            a["status"].replace("_", " "), c["prediction"]["risk"] if c["prediction"] else "No data")])
    return Response("﻿" + buffer.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=attendance_report.csv"})


@bp.get("/model-info")
@login_required
def model_info():
    path = OUT / "metrics.json"
    if not path.exists():
        raise ApiError("Train the model first: python -m ml.train_model", 404)
    return jsonify(json.loads(path.read_text()))
