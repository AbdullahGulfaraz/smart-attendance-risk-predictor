"""Generate the synthetic attendance dataset.

    python -m ml.generate_dataset

Each row is one simulated student in one course. We simulate EVERY class of the
semester, then take a "snapshot" part-way through. The input columns describe
only what was known at the snapshot; the label comes from how the semester
actually ENDED. The model therefore learns to forecast, not to re-compute the
current percentage.
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from ml.features import allowed_absences, risk_label

DATA_PATH = Path(__file__).parent / "data" / "attendance_dataset.csv"


def simulate_student(rng: np.random.Generator) -> dict:
    weeks = int(rng.integers(13, 18))
    per_week = int(rng.choice([1, 2, 3], p=[0.2, 0.6, 0.2]))
    total = weeks * per_week
    required = float(rng.choice([75, 80, 70], p=[0.8, 0.1, 0.1]))

    # Personal tendency to be absent (mean ~0.17, long tail of frequent absentees)
    base = rng.beta(1.7, 8.0)
    # Some students slip (or improve) as the semester goes on
    drift = rng.normal(0.03, 0.08)

    absent = []
    previous_absent = False
    for i in range(total):
        p = base + drift * (i / total)
        if previous_absent:          # absences tend to cluster (illness, travel)
            p += 0.10
        previous_absent = bool(rng.random() < np.clip(p, 0.0, 0.95))
        absent.append(previous_absent)

    held = int(rng.integers(max(2, round(total * 0.10)), round(total * 0.90) + 1))
    held = min(held, total - 1)
    absences = int(sum(absent[:held]))
    final_pct = 100.0 * (total - sum(absent)) / total

    return {
        "total_classes": total,
        "classes_held": held,
        "absences": absences,
        "required_percentage": required,
        "attendance_percentage": round(100.0 * (held - absences) / held, 2),
        "remaining_classes": total - held,
        "allowed_absences": allowed_absences(total, required),
        "final_attendance_percentage": round(final_pct, 2),  # outcome, NOT an input
        "risk_category": risk_label(final_pct, required),
    }


def generate(n_rows: int = 5000, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    return pd.DataFrame([simulate_student(rng) for _ in range(n_rows)])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=int, default=5000)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    if args.rows < 1000:
        parser.error("the project needs at least 1000 rows")

    df = generate(args.rows, args.seed)
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(DATA_PATH, index=False)
    print(f"Saved {len(df)} rows to {DATA_PATH}")
    print(df["risk_category"].value_counts().to_string())


if __name__ == "__main__":
    main()
