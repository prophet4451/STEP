import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from calories import estimate_calories, met_for


class CaloriesTests(unittest.TestCase):
    def test_met_keywords(self):
        self.assertEqual(met_for("跑步"), 8.0)
        self.assertEqual(met_for(" 慢跑 "), 8.0)
        self.assertEqual(met_for("快走"), 4.3)
        self.assertEqual(met_for("瑜伽"), 2.5)
        self.assertEqual(met_for("打游戏"), 4.0)

    def test_estimate(self):
        self.assertEqual(estimate_calories("跑步", 30), 260)
        self.assertEqual(estimate_calories("跑步", 30, weight_kg=70), 280)
        self.assertEqual(estimate_calories("打坐", 60, 60), 240)

    def test_invalid_minutes(self):
        with self.assertRaises(ValueError):
            estimate_calories("跑步", -5)


if __name__ == "__main__":
    unittest.main()
