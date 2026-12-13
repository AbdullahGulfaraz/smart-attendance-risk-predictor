"""End-to-end API tests against a REAL MySQL server (XAMPP must be running).

They create two temporary accounts and delete them afterwards.
"""
import unittest
import uuid

from app import create_app
from app.db import query_one


class ApiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app({"TESTING": True})
        try:
            with cls.app.app_context():
                query_one("SELECT COUNT(*) AS n FROM users")
        except Exception as error:
            raise unittest.SkipTest(f"MySQL not available: {error}")

    def setUp(self):
        self.client = self.app.test_client()
        self.users = []
        self.auth = self.register()

    def tearDown(self):
        for headers in self.users:
            self.client.delete("/api/profile", json={"password": "Passw0rd1"}, headers=headers)

    def register(self):
        response = self.client.post("/api/auth/register", json={
            "full_name": "Test", "email": f"test-{uuid.uuid4().hex[:10]}@example.com",
            "password": "Passw0rd1"})
        self.assertEqual(response.status_code, 201, response.get_json())
        headers = {"Authorization": f"Bearer {response.get_json()['token']}"}
        self.users.append(headers)
        return headers

    def post(self, url, payload, status=201, headers=None):
        response = self.client.post(url, json=payload, headers=headers or self.auth)
        self.assertEqual(response.status_code, status, response.get_json())
        return response.get_json()

    def make_course(self):
        semester = self.post("/api/semesters", {"name": "Fall", "start_date": "2026-09-07",
                                                "end_date": "2027-01-10", "exam_weeks": 2})
        course = self.post(f"/api/semesters/{semester['id']}/courses", {
            "name": "AI", "code": "cs-1", "credit_hours": 3, "weekdays": [0, 2]})
        return semester, course

    def test_full_flow(self):
        semester, course = self.make_course()
        self.assertEqual(course["attendance"]["expected_classes"], 32)
        self.assertIsNone(course["prediction"])

        self.post(f"/api/semesters/{semester['id']}/holidays",
                  {"name": "Eid", "start_date": "2026-09-14", "end_date": "2026-09-16"})
        saved = self.post(f"/api/courses/{course['id']}/attendance", {"classes_held": 20, "absences": 2})
        self.assertEqual(saved["attendance"]["expected_classes"], 30)
        self.assertEqual(saved["attendance"]["attendance_percentage"], 90.0)
        self.assertIn(saved["prediction"]["risk"], ("Safe", "Be Careful", "At Risk"))

        sim = self.post(f"/api/courses/{course['id']}/simulate", {"miss": 8}, status=200)
        self.assertEqual(sim["attendance"]["absences"], 10)

        detail = self.client.get(f"/api/courses/{course['id']}", headers=self.auth).get_json()
        self.assertEqual(len(detail["history"]), 1)
        overview = self.client.get(f"/api/semesters/{semester['id']}", headers=self.auth).get_json()
        self.assertEqual(overview["overall"]["attendance_percentage"], 90.0)
        report = self.client.get(f"/api/semesters/{semester['id']}/report.csv", headers=self.auth)
        self.assertIn("CS-1", report.get_data(as_text=True))

    def test_validation(self):
        semester, course = self.make_course()
        url = f"/api/courses/{course['id']}/attendance"
        self.post(url, {"classes_held": 5, "absences": 9}, status=400)
        self.post(url, {"classes_held": -1, "absences": 0}, status=400)
        self.post(url, {"classes_held": 2.5, "absences": 0}, status=400)
        self.post("/api/semesters", {"name": "x", "start_date": "2026-09-07",
                                     "end_date": "2026-09-01"}, status=400)
        self.post(f"/api/semesters/{semester['id']}/courses",
                  {"name": "Dup", "code": "CS-1", "credit_hours": 3, "weekdays": [1]}, status=409)
        self.post(f"/api/courses/{course['id']}/simulate", {"miss": 99}, status=400)

    def test_users_cannot_see_each_other(self):
        semester, course = self.make_course()
        other = self.register()
        for url in (f"/api/semesters/{semester['id']}", f"/api/courses/{course['id']}",
                    f"/api/semesters/{semester['id']}/report.csv"):
            self.assertEqual(self.client.get(url, headers=other).status_code, 404, url)
        self.post(f"/api/courses/{course['id']}/attendance", {"classes_held": 1, "absences": 0},
                  status=404, headers=other)

    def test_login_required_and_wrong_password(self):
        self.assertEqual(self.client.get("/api/semesters").status_code, 401)
        mail = self.client.get("/api/profile", headers=self.auth).get_json()["email"]
        self.assertEqual(self.client.post("/api/auth/login", json={
            "email": mail, "password": "wrong"}).status_code, 401)


if __name__ == "__main__":
    unittest.main()
