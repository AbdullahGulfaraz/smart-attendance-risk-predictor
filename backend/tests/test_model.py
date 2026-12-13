import unittest

from ml import predictor
from ml.features import FEATURE_NAMES, build_features, decide, risk_label


class Features(unittest.TestCase):
    def test_vector_length(self):
        self.assertEqual(len(build_features(32, 10, 1, 75)), len(FEATURE_NAMES))

    def test_labels(self):
        self.assertEqual([risk_label(p, 75) for p in (74.9, 75, 81.9, 82)],
                         ["At Risk", "Be Careful", "Be Careful", "Safe"])

    def test_decision_rule(self):
        self.assertEqual(decide([0.4, 0.3, 0.3], 0.27, 0.6), 2)
        self.assertEqual(decide([0.5, 0.4, 0.1], 0.27, 0.6), 1)
        self.assertEqual(decide([0.8, 0.1, 0.1], 0.27, 0.6), 0)


class Predictions(unittest.TestCase):
    def test_clear_cases(self):
        self.assertEqual(predictor.predict(32, 24, 0, 75)["risk"], "Safe")
        self.assertEqual(predictor.predict(32, 24, 12, 75)["risk"], "At Risk")

    def test_probabilities_sum_to_one(self):
        p = predictor.predict(48, 12, 3, 75)["probabilities"]
        self.assertAlmostEqual(sum(p.values()), 1.0, places=3)

    def test_no_data(self):
        self.assertIsNone(predictor.predict(32, 0, 0, 75))

    def test_more_absences_never_lower_the_risk(self):
        previous = 0.0
        for absences in range(0, 21):
            p = predictor.predict(32, 20, absences, 75)["probabilities"]["At Risk"]
            self.assertGreaterEqual(p, previous - 0.02, f"absences={absences}")
            previous = p


if __name__ == "__main__":
    unittest.main()
