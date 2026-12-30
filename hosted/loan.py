"""Level monthly instalments for a fixed nominal annual interest rate."""
from math import expm1, isfinite, log1p


def annuity_factor(annual_percent, months):
    if not isinstance(months, int) or months < 1:
        raise ValueError("Tenure must be a positive whole number of months.")
    if not isfinite(annual_percent) or annual_percent < 0:
        raise ValueError("Rate must be nonnegative and finite.")
    rate = annual_percent / 1200
    return -expm1(-months * log1p(rate)) / rate if rate else months
