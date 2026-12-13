from flask import Blueprint, g, jsonify

from app import services
from app import validation as v
from app.db import commit, execute, query, query_one
from app.errors import ApiError
from app.security import login_required

bp = Blueprint("courses", __name__)


def _course_fields(semester_id, course_id=0):
    data = v.body()
    name = v.text(data, "name", "Course name", 100)
    code = v.text(data, "code", "Course code", 20).upper()
    credit_hours = v.integer(data, "credit_hours", "Credit hours", 1, 6)
    required = v.integer(data, "required_percentage", "Required attendance %", 60, 90, default=75)
    weekdays = data.get("weekdays")
    if (not isinstance(weekdays, list) or not weekdays
            or any(type(d) is not int or not 0 <= d <= 6 for d in weekdays)):
        raise ApiError("Select at least one class day.")
    if query_one("SELECT id FROM courses WHERE semester_id = %s AND code = %s AND id <> %s",
                 (semester_id, code, course_id)):
        raise ApiError(f"Course {code} is already in this semester.", 409)
    return (name, code, credit_hours, required), sorted(set(weekdays))


def _save_schedule(course_id, weekdays):
    execute("DELETE FROM class_schedules WHERE course_id = %s", (course_id,))
    for day in weekdays:
        execute("INSERT INTO class_schedules (course_id, weekday) VALUES (%s, %s)", (course_id, day))


def _view(course_id):
    course = services.own_course(course_id, g.user["id"])
    semester = services.own_semester(course["semester_id"], g.user["id"])
    return services.course_view(course, semester, services.holidays_of(semester["id"]))


@bp.post("/semesters/<int:semester_id>/courses")
@login_required
def create_course(semester_id):
    services.own_semester(semester_id, g.user["id"])
    fields, weekdays = _course_fields(semester_id)
    course_id = execute(
        "INSERT INTO courses (semester_id, name, code, credit_hours, required_percentage) "
        "VALUES (%s, %s, %s, %s, %s)", (semester_id, *fields))
    _save_schedule(course_id, weekdays)
    commit()
    return jsonify(_view(course_id)), 201


@bp.get("/courses/<int:course_id>")
@login_required
def get_course(course_id):
    history = query(
        "SELECT a.classes_held, a.absences, a.recorded_at, p.total_classes, p.attendance_percentage, "
        "p.risk_category, p.probability_at_risk FROM attendance_records a "
        "LEFT JOIN predictions p ON p.attendance_record_id = a.id "
        "JOIN courses c ON c.id = a.course_id JOIN semesters s ON s.id = c.semester_id "
        "WHERE a.course_id = %s AND s.user_id = %s ORDER BY a.id", (course_id, g.user["id"]))
    view = _view(course_id)
    view["history"] = [{
        "classes_held": h["classes_held"], "absences": h["absences"],
        "recorded_at": h["recorded_at"].isoformat(),
        "attendance_percentage": None if h["attendance_percentage"] is None
        else float(h["attendance_percentage"]),
        "risk": h["risk_category"],
    } for h in history]
    return jsonify(view)


@bp.put("/courses/<int:course_id>")
@login_required
def update_course(course_id):
    course = services.own_course(course_id, g.user["id"])
    fields, weekdays = _course_fields(course["semester_id"], course_id)
    execute("UPDATE courses SET name = %s, code = %s, credit_hours = %s, required_percentage = %s "
            "WHERE id = %s", (*fields, course_id))
    _save_schedule(course_id, weekdays)
    commit()
    return jsonify(_view(course_id))


@bp.delete("/courses/<int:course_id>")
@login_required
def delete_course(course_id):
    services.own_course(course_id, g.user["id"])
    execute("DELETE FROM courses WHERE id = %s", (course_id,))
    commit()
    return "", 204
