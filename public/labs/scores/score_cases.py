"""Copy beside score_mean.py in a scratch directory. Two cases fail at first."""

from decimal import Decimal
import unittest

from score_mean import score_mean


class ScoreTests(unittest.TestCase):
    def test_mixed(self):
        self.assertEqual(score_mean(list(map(Decimal, ["0.80", "1.20", "0.40"]))), "0.60")

    def test_endpoints(self):
        self.assertEqual(score_mean([Decimal("0"), Decimal("1")]), "0.50")

    def test_no_valid(self):
        self.assertIsNone(score_mean([Decimal("-1"), Decimal("2")]))

    def test_empty(self):
        self.assertIsNone(score_mean([]))

    def test_half_up(self):
        self.assertEqual(score_mean([Decimal("0.125")]), "0.13")


if __name__ == "__main__":
    unittest.main()
