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

    def test_decimal_reference(self):
        from decimal import Decimal, localcontext
        from hosted.loan import annuity_factor as hosted
        self.assertIs(hosted, annuity_factor)
        with localcontext() as ctx:
            ctx.prec = 60
            for months in (1, 12, 600):
                for rate in (0, 1e-12, 12, 100):
                    annual = Decimal(str(rate))
                    r = annual / 1200
                    factor = (1 - (1 + r) ** -months) / r if r else Decimal(months)
                    self.assertEqual(f"{100000 / hosted(rate, months):.2f}",
                                     f"{Decimal(100000) / factor:.2f}")
