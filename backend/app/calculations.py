"""Exact attendance mathematics (no AI here). Pure functions, easy to test."""
import math
from datetime import date, timedelta

EPS = 1e-9


def teaching_end(start: date, end: date, exam_weeks: int) -> date:
    """Examination weeks are taken off the end of the semester."""
    return end - timedelta(weeks=exam_weeks)


def class_dates(start: date, end: date, exam_weeks: int, weekdays, holidays) -> list:
    """Every date on which a class is expected.

    weekdays: iterable of ints, 0 = Monday. holidays: [(first_day, last_day)].
    Overlapping holidays are harmless: a date is either off or not.
    """
    days = set(weekdays)
    result = []
    current, last = start, teaching_end(start, end, exam_weeks)
    while current <= last:
        if current.weekday() in days and not any(a <= current <= b for a, b in holidays):
            result.append(current)
        current += timedelta(days=1)
    return result


def summarize(expected: int, held: int, absences: int, required: float) -> dict:
    """Attendance position of one course.

    expected  classes the calendar predicts for the whole semester
    held      classes held so far (entered by the student)
    """
    total = max(expected, held)               # extra / make-up classes count too
    attended = held - absences
    remaining = total - held
    needed_total = math.ceil(required * total / 100 - EPS)
    allowed = total - needed_total            # absences allowed in the whole semester
    can_miss = max(0, min(allowed - absences, remaining))
    percentage = round(100 * attended / held, 2) if held else None
    best_possible = round(100 * (total - absences) / total, 2) if total else None
    worst_possible = round(100 * attended / total, 2) if total else None

    classes_to_recover = None
    if held == 0:
        status = "no_data"
    elif absences > allowed:
        status = "cannot_recover"             # even 100% from now on is not enough
    elif 100 * attended < required * held - EPS:
        status = "below_requirement"
        if required < 100:
            classes_to_recover = math.ceil((required * held - 100 * attended) / (100 - required) - EPS)
    elif can_miss == 0 and remaining > 0:
        status = "no_misses_left"
    else:
        status = "on_track"

    return {
        "expected_classes": expected,
        "total_classes": total,
        "classes_held": held,
        "absences": absences,
        "attended": attended,
        "remaining_classes": remaining,
        "attendance_percentage": percentage,
        "required_percentage": required,
        "allowed_absences": allowed,
        "can_miss": can_miss,
        "must_attend_remaining": max(0, remaining - can_miss) if status != "cannot_recover" else remaining,
        "classes_to_recover": classes_to_recover,
        "best_possible_percentage": best_possible,
        "worst_possible_percentage": worst_possible,
        "status": status,
    }
