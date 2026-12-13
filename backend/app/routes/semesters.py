from flask import Blueprint, g, jsonify

from app import calculations, services
from app import validation as v
from app.db import commit, execute, query
from app.errors import ApiError
from app.security import login_required

bp = Blueprint("semesters", __name__)


def _semester_fields():
    data = v.body()
    name = v.text(data, "name", "Semester name", 80)
    start = v.iso_date(data, "start_date", "Start date")
    end = v.iso_date(data, "end_date", "End date")
    exam_weeks = v.integer(data, "exam_weeks", "Examination weeks", 0, 8, default=0)
    if end <= start:
        raise ApiError("End date must be after the start date.")
    if (end - start).days > 366:
        raise ApiError("A semester cannot be longer than one year.")
    if calculations.teaching_end(start, end, exam_weeks) < start:
        raise ApiError("Examination weeks leave no teaching time.")
    return name, start, end, exam_weeks


@bp.get("/semesters")
@login_required
def list_semesters():
    rows = query("SELECT s.*, COUNT(c.id) AS course_count FROM semesters s "
                 "LEFT JOIN courses c ON c.semester_id = s.id WHERE s.user_id = %s "
                 "GROUP BY s.id ORDER BY s.start_date DESC", (g.user["id"],))
    return jsonify([{**services.semester_json(r), "course_count": r["course_count"]} for r in rows])


@bp.post("/semesters")
@login_required
def create_semester():
    fields = _semester_fields()
    semester_id = execute(
        "INSERT INTO semesters (user_id, name, start_date, end_date, exam_weeks) "
        "VALUES (%s, %s, %s, %s, %s)", (g.user["id"], *fields))
    commit()
    semester = services.own_semester(semester_id, g.user["id"])
    return jsonify(services.semester_json(semester, [])), 201


@bp.get("/semesters/<int:semester_id>")
@login_required
def get_semester(semester_id):
    """Semester, holidays, every course with maths + AI, and overall totals."""
    semester = services.own_semester(semester_id, g.user["id"])
    return jsonify(services.semester_overview(semester))


@bp.put("/semesters/<int:semester_id>")
@login_required
def update_semester(semester_id):
    services.own_semester(semester_id, g.user["id"])
    execute("UPDATE semesters SET name = %s, start_date = %s, end_date = %s, exam_weeks = %s "
            "WHERE id = %s", (*_semester_fields(), semester_id))
    commit()
    semester = services.own_semester(semester_id, g.user["id"])
    return jsonify(services.semester_json(semester, services.holidays_of(semester_id)))


@bp.delete("/semesters/<int:semester_id>")
@login_required
def delete_semester(semester_id):
    services.own_semester(semester_id, g.user["id"])
    execute("DELETE FROM semesters WHERE id = %s", (semester_id,))
    commit()
    return "", 204


@bp.post("/semesters/<int:semester_id>/holidays")
@login_required
def add_holiday(semester_id):
    semester = services.own_semester(semester_id, g.user["id"])
    data = v.body()
    name = v.text(data, "name", "Holiday name", 80)
    start = v.iso_date(data, "start_date", "Holiday start")
    end = v.iso_date({"end": data.get("end_date") or data.get("start_date")}, "end", "Holiday end")
    if end < start:
        raise ApiError("Holiday end must not be before its start.")
    if start < semester["start_date"] or end > semester["end_date"]:
        raise ApiError("Holiday must fall inside the semester dates.")
    holiday_id = execute("INSERT INTO holidays (semester_id, name, start_date, end_date) "
                         "VALUES (%s, %s, %s, %s)", (semester_id, name, start, end))
    commit()
    return jsonify(id=holiday_id, name=name, start_date=start.isoformat(),
                   end_date=end.isoformat()), 201


@bp.delete("/semesters/<int:semester_id>/holidays/<int:holiday_id>")
@login_required
def delete_holiday(semester_id, holiday_id):
    services.own_semester(semester_id, g.user["id"])
    execute("DELETE FROM holidays WHERE id = %s AND semester_id = %s", (holiday_id, semester_id))
    commit()
    return "", 204
