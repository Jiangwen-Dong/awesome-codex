"""Starter for From Prompt to Patch. This version contains two deliberate bugs."""

from decimal import Decimal, ROUND_HALF_UP


def score_mean(scores):
    """Return the mean of scores in [0, 1] as text, or None if none qualify."""
    valid = [value for value in scores if 0 <= value <= 1]
    if not scores:
        return None
    mean = sum(valid, Decimal(0)) / len(scores)
    return str(mean.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
