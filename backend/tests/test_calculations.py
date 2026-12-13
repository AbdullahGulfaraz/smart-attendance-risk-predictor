import unittest
from datetime import date

from app.calculations import class_dates, summarize


class ClassDates(unittest.TestCase):
    START, END = date(2026, 9, 7), date(2026, 10, 4)  # Monday .. Sunday, 4 weeks

    def test_counts_selected_weekdays(self):
        self.assertEqual(len(class_dates(self.START, self.END, 0, [0, 2], [])), 8)

    def test_holidays_are_skipped_and_may_overlap(self):
        holidays = [(date(2026, 9, 14), date(2026, 9, 16)), (date(2026, 9, 16), date(2026, 9, 16))]
        self.assertEqual(len(class_dates(self.START, self.END, 0, [0, 2], holidays)), 6)

    def test_exam_weeks_removed_from_end(self):
        self.assertEqual(len(class_dates(self.START, self.END, 1, [0, 2], [])), 6)


class Summary(unittest.TestCase):
    def test_on_track(self):
        s = summarize(32, 20, 2, 75)
        self.assertEqual((s["attended"], s["attendance_percentage"]), (18, 90.0))
        self.assertEqual((s["allowed_absences"], s["can_miss"], s["remaining_classes"]), (8, 6, 12))
        self.assertEqual(s["status"], "on_track")

    def test_below_but_recoverable(self):
        s = summarize(40, 10, 4, 75)
        self.assertEqual(s["status"], "below_requirement")
        self.assertEqual(s["classes_to_recover"], 6)  # (6+6)/(10+6) = 75 %

    def test_cannot_recover(self):
        s = summarize(32, 28, 12, 75)
        self.assertEqual((s["status"], s["can_miss"]), ("cannot_recover", 0))
        self.assertEqual(s["best_possible_percentage"], 62.5)

    def test_exactly_on_the_limit(self):
        s = summarize(32, 20, 8, 75)
        self.assertEqual(s["can_miss"], 0)
        self.assertEqual(s["best_possible_percentage"], 75.0)

    def test_no_data_and_extra_classes(self):
        self.assertIsNone(summarize(30, 0, 0, 75)["attendance_percentage"])
        s = summarize(30, 33, 3, 75)
        self.assertEqual((s["total_classes"], s["remaining_classes"]), (33, 0))

    def test_can_miss_is_exact_for_every_case(self):
        """Brute force: missing can_miss keeps the rule, one more breaks it."""
        for total in range(1, 60):
            for required in (60, 70, 75, 80, 85, 90):
                for held in range(0, total + 1, 3):
                    for absences in range(0, held + 1, 2):
                        s = summarize(total, held, absences, required)
                        if s["status"] == "cannot_recover":
                            continue
                        final = total - absences - s["can_miss"]
                        self.assertGreaterEqual(100 * final, required * total)
                        if s["can_miss"] < s["remaining_classes"]:
                            self.assertLess(100 * (final - 1), required * total)


if __name__ == "__main__":
    unittest.main()
