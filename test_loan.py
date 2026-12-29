import unittest
from utils.loan import annuity_factor


class TestAnnuity(unittest.TestCase):
    def test_zero_interest(self):
        self.assertEqual(120000 / annuity_factor(0, 12), 10000)

    def test_regular_loan(self):
        factor = annuity_factor(12, 12)
        self.assertAlmostEqual(100000 / factor, 8884.88, places=2)
        self.assertAlmostEqual(100000 / factor * factor, 100000)

    def test_invalid(self):
        for rate, term in [(-1, 12), (float("inf"), 3), (0, 0), (0, 1.5)]:
            with self.assertRaises(ValueError):
                annuity_factor(rate, term)
