"""Feature engineering shared by training AND live prediction.

Using one function for both is what guarantees the web application feeds the
model exactly the same numbers it was trained on (no train/serve skew).
"""
import math

FEATURE_NAMES = [
    "margin_pct",           # current attendance % minus required %
    "progress",             # fraction of the semester's classes already held
    "margin_x_progress",    # a margin late in the semester is more trustworthy
    "allowance_used",       # absences / absences allowed for the whole semester
    "future_headroom_pct",  # absence rate still affordable minus current absence rate
    "projected_margin",     # forecast final % minus required %
    "projected_z",          # that forecast margin divided by its uncertainty
    "band_distance",        # distance of the forecast from the "Be Careful" band
]

FEATURE_LABELS = {
    "margin_pct": "Margin above requirement",
    "progress": "Semester progress",
    "margin_x_progress": "Margin x progress",
    "allowance_used": "Absence allowance used",
    "future_headroom_pct": "Headroom for future absences",
    "projected_margin": "Projected final margin",
    "projected_z": "Margin / forecast uncertainty",
    "band_distance": "Distance from careful band",
}

# Class index order used everywhere
LABELS = ["Safe", "Be Careful", "At Risk"]

# Prior belief about a student's absence rate: about 1 class in 6, worth 6 classes
# of evidence. It stops 1 absence in 2 classes from being read as "50% forever".
PRIOR_ABSENCES, PRIOR_CLASSES = 1.0, 6.0

# "Be Careful" = finishes above the requirement but by less than this many points
CAREFUL_BAND = 7.0


def allowed_absences(total_classes: int, required_pct: float) -> int:
    """Most classes that can be missed in the semester while meeting the rule."""
    needed = math.ceil(required_pct * total_classes / 100 - 1e-9)
    return total_classes - needed


def build_features(total_classes, classes_held, absences, required_pct):
    """Return the feature list (same order as FEATURE_NAMES)."""
    if total_classes <= 0 or classes_held <= 0:
        raise ValueError("total_classes and classes_held must be positive")

    current_pct = 100.0 * (classes_held - absences) / classes_held
    margin = current_pct - required_pct
    progress = min(classes_held / total_classes, 1.0)

    allowed = allowed_absences(total_classes, required_pct)
    allowance_used = absences / allowed if allowed > 0 else float(absences + 1)

    remaining = max(total_classes - classes_held, 0)
    if remaining > 0:
        affordable_rate = 100.0 * (allowed - absences) / remaining
    else:
        affordable_rate = 100.0 if absences <= allowed else -100.0
    headroom = affordable_rate - (100.0 - current_pct)

    # Forecast of the final percentage using a smoothed absence rate
    rate = (absences + PRIOR_ABSENCES) / (classes_held + PRIOR_CLASSES)
    final_total = max(total_classes, classes_held)
    projected = 100.0 * (final_total - absences - rate * remaining) / final_total
    projected_margin = projected - required_pct
    spread = math.sqrt(remaining * rate * (1 - rate) * (1 + remaining / (classes_held + PRIOR_CLASSES)))
    uncertainty = 100.0 * spread / final_total + 1.0

    return [
        margin,
        progress,
        margin * progress,
        min(allowance_used, 3.0),            # clip extreme ratios
        max(-100.0, min(headroom, 100.0)),
        projected_margin,
        projected_margin / uncertainty,
        abs(projected_margin - CAREFUL_BAND / 2),
    ]


def risk_label(final_pct: float, required_pct: float) -> str:
    """Ground-truth label, decided from the END-OF-SEMESTER attendance."""
    if final_pct < required_pct - 1e-9:
        return "At Risk"
    if final_pct < required_pct + CAREFUL_BAND - 1e-9:
        return "Be Careful"
    return "Safe"


def decide(probabilities, at_risk_threshold: float, safe_threshold: float) -> int:
    """Turn [P(Safe), P(Be Careful), P(At Risk)] into a class index.

    Missing a student who will fall short is worse than a false alarm, so we do
    not simply take the most probable class. Both thresholds are chosen on the
    training data only (see train_model.choose_thresholds).
    """
    if probabilities[2] >= at_risk_threshold:
        return 2
    return 0 if probabilities[0] >= safe_threshold else 1
