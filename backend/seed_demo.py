"""Optional: create a demo account with sample data.   python seed_demo.py

Login:  demo@student.edu  /  Demo@1234
Running it again resets only the demo account.
"""
from datetime import date, timedelta

from app import create_app

DEMO_EMAIL, DEMO_PASSWORD = "demo@student.edu", "Demo@1234"

# code, name, credit hours, weekdays (0 = Monday), attendance updates (held, absences)
COURSES = [
    ("CS-301", "Artificial Intelligence", 3, [0, 2], [(8, 0), (15, 1), (22, 1)]),
    ("CS-302", "Database Systems", 3, [1, 3], [(8, 1), (16, 3), (23, 5)]),
    ("CS-303", "Operating Systems", 3, [0, 3], [(7, 1), (14, 4), (22, 8)]),
    ("MT-204", "Linear Algebra", 3, [2, 4], [(8, 0), (15, 2), (21, 3)]),
    ("HU-101", "Technical Writing", 2, [4], [(4, 1), (8, 3), (11, 6)]),
]


def main():
    app = create_app()
    client = app.test_client()
    with app.app_context():
        from app.db import commit, execute
        execute("DELETE FROM users WHERE email = %s", (DEMO_EMAIL,))
        commit()

    def post(url, payload, headers=None):
        response = client.post(url, json=payload, headers=headers)
        if response.status_code >= 300:
            raise SystemExit(f"{url} failed: {response.get_json()}")
        return response.get_json()

    token = post("/api/auth/register", {"full_name": "Demo Student", "email": DEMO_EMAIL,
                                        "registration_no": "DEMO-001",
                                        "password": DEMO_PASSWORD})["token"]
    auth = {"Authorization": f"Bearer {token}"}
    # A semester that is about two thirds finished, whenever you run this
    today = date.today()
    start = today - timedelta(days=today.weekday()) - timedelta(weeks=12)
    semester = post("/api/semesters", {
        "name": "Demo Semester", "start_date": start.isoformat(),
        "end_date": (start + timedelta(weeks=18, days=4)).isoformat(), "exam_weeks": 2}, auth)
    for name, offset, length in [("Public holiday", 8, 1), ("Mid-semester break", 56, 5)]:
        first = start + timedelta(days=offset)
        post(f"/api/semesters/{semester['id']}/holidays", {
            "name": name, "start_date": first.isoformat(),
            "end_date": (first + timedelta(days=length - 1)).isoformat()}, auth)
    for code, name, hours, days, updates in COURSES:
        course = post(f"/api/semesters/{semester['id']}/courses", {
            "code": code, "name": name, "credit_hours": hours,
            "required_percentage": 75, "weekdays": days}, auth)
        for held, absences in updates:
            post(f"/api/courses/{course['id']}/attendance",
                 {"classes_held": held, "absences": absences}, auth)
    print(f"Demo data ready. Log in with {DEMO_EMAIL} / {DEMO_PASSWORD}")


if __name__ == "__main__":
    main()
