"""Database look-ups (always filtered by owner) and the course "view model"."""
from app import calculations
from app.db import query, query_one
from app.errors import ApiError
from ml import predictor

WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def own_semester(semester_id: int, user_id: int) -> dict:
    row = query_one("SELECT * FROM semesters WHERE id = %s AND user_id = %s", (semester_id, user_id))
    if not row:
        raise ApiError("Semester not found.", 404)
    return row


def own_course(course_id: int, user_id: int) -> dict:
    row = query_one(
        "SELECT c.* FROM courses c JOIN semesters s ON s.id = c.semester_id "
        "WHERE c.id = %s AND s.user_id = %s", (course_id, user_id))
    if not row:
        raise ApiError("Course not found.", 404)
    return row


def holidays_of(semester_id: int) -> list:
    return query("SELECT * FROM holidays WHERE semester_id = %s ORDER BY start_date", (semester_id,))


def holiday_json(row):
    return {"id": row["id"], "name": row["name"],
            "start_date": row["start_date"].isoformat(), "end_date": row["end_date"].isoformat()}


def semester_json(semester: dict, holidays: list | None = None) -> dict:
    start, end = semester["start_date"], semester["end_date"]
    last = calculations.teaching_end(start, end, semester["exam_weeks"])
    teaching_days = calculations.class_dates(
        start, end, semester["exam_weeks"], range(5),
        [(h["start_date"], h["end_date"]) for h in holidays or []])
    result = {
        "id": semester["id"], "name": semester["name"],
        "start_date": start.isoformat(), "end_date": end.isoformat(),
        "exam_weeks": semester["exam_weeks"], "teaching_end_date": last.isoformat(),
    }
    if holidays is not None:
        result["holidays"] = [holiday_json(h) for h in holidays]
        result["teaching_weekdays"] = len(teaching_days)
    return result


def expected_classes(semester: dict, weekdays: list, holidays: list) -> int:
    return len(calculations.class_dates(
        semester["start_date"], semester["end_date"], semester["exam_weeks"], weekdays,
        [(h["start_date"], h["end_date"]) for h in holidays]))


def weekdays_of(course_id: int) -> list:
    rows = query("SELECT weekday FROM class_schedules WHERE course_id = %s ORDER BY weekday", (course_id,))
    return [r["weekday"] for r in rows]


def latest_record(course_id: int):
    return query_one("SELECT * FROM attendance_records WHERE course_id = %s ORDER BY id DESC LIMIT 1",
                     (course_id,))


def evaluate(expected: int, held: int, absences: int, required: float):
    """Mathematics and AI prediction, deliberately kept as two separate results."""
    maths = calculations.summarize(expected, held, absences, required)
    ai = predictor.predict(maths["total_classes"], held, absences, required)
    return maths, ai


def course_view(course: dict, semester: dict, holidays: list) -> dict:
    weekdays = weekdays_of(course["id"])
    record = latest_record(course["id"])
    held = record["classes_held"] if record else 0
    absences = record["absences"] if record else 0
    maths, ai = evaluate(expected_classes(semester, weekdays, holidays), held, absences,
                         float(course["required_percentage"]))
    return {
        "id": course["id"], "semester_id": course["semester_id"],
        "name": course["name"], "code": course["code"], "credit_hours": course["credit_hours"],
        "required_percentage": float(course["required_percentage"]),
        "weekdays": weekdays, "weekday_names": [WEEKDAYS[d] for d in weekdays],
        "updated_at": record["recorded_at"].isoformat() if record else None,
        "attendance": maths, "prediction": ai,
    }


def semester_overview(semester: dict) -> dict:
    holidays = holidays_of(semester["id"])
    courses = query("SELECT * FROM courses WHERE semester_id = %s ORDER BY code", (semester["id"],))
    views = [course_view(c, semester, holidays) for c in courses]
    held = sum(v["attendance"]["classes_held"] for v in views)
    absences = sum(v["attendance"]["absences"] for v in views)
    risks = {"Safe": 0, "Be Careful": 0, "At Risk": 0, "No data": 0}
    for view in views:
        risks[view["prediction"]["risk"] if view["prediction"] else "No data"] += 1
    return {
        "semester": semester_json(semester, holidays),
        "courses": views,
        "overall": {
            "course_count": len(views),
            "classes_held": held,
            "absences": absences,
            "attended": held - absences,
            "attendance_percentage": round(100 * (held - absences) / held, 2) if held else None,
            "expected_classes": sum(v["attendance"]["total_classes"] for v in views),
            "below_requirement": sum(v["attendance"]["status"] in ("below_requirement", "cannot_recover")
                                     for v in views),
            "risk_counts": risks,
        },
    }
