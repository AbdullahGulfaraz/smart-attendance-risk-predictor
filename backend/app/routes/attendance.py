from flask import Blueprint, g, jsonify

from app import services
from app import validation as v
from app.db import commit, execute
from app.errors import ApiError
from app.security import login_required

bp = Blueprint("attendance", __name__)


def _context(course_id):
    course = services.own_course(course_id, g.user["id"])
    semester = services.own_semester(course["semester_id"], g.user["id"])
    return course, semester, services.holidays_of(semester["id"])


@bp.post("/courses/<int:course_id>/attendance")
@login_required
def save_attendance(course_id):
    """The student enters only two numbers: classes held and absences."""
    course, semester, holidays = _context(course_id)
    data = v.body()
    held = v.integer(data, "classes_held", "Classes held", 0, 400)
    absences = v.integer(data, "absences", "Absences", 0, 400)
    if absences > held:
        raise ApiError("Absences cannot be more than classes held.")

    record_id = execute(
        "INSERT INTO attendance_records (course_id, classes_held, absences) VALUES (%s, %s, %s)",
        (course_id, held, absences))
    expected = services.expected_classes(semester, services.weekdays_of(course_id), holidays)
    maths, ai = services.evaluate(expected, held, absences, float(course["required_percentage"]))
    if ai:
        p = ai["probabilities"]
        execute(
            "INSERT INTO predictions (attendance_record_id, total_classes, attendance_percentage, "
            "risk_category, probability_safe, probability_careful, probability_at_risk) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s)",
            (record_id, maths["total_classes"], maths["attendance_percentage"], ai["risk"],
             p["Safe"], p["Be Careful"], p["At Risk"]))
    commit()
    return jsonify(services.course_view(course, semester, holidays)), 201


@bp.post("/courses/<int:course_id>/simulate")
@login_required
def simulate(course_id):
    """What if I attend X and miss Y of the coming classes? Nothing is saved."""
    course, semester, holidays = _context(course_id)
    data = v.body()
    attend = v.integer(data, "attend", "Classes attended", 0, 400, default=0)
    miss = v.integer(data, "miss", "Classes missed", 0, 400, default=0)
    current = services.course_view(course, semester, holidays)["attendance"]
    if attend + miss > current["remaining_classes"]:
        raise ApiError(f"Only {current['remaining_classes']} classes remain.")
    maths, ai = services.evaluate(
        current["expected_classes"], current["classes_held"] + attend + miss,
        current["absences"] + miss, float(course["required_percentage"]))
    return jsonify(attendance=maths, prediction=ai)
