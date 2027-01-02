"""Fixed-budget decision errors from the frozen synthetic design."""

import hashlib
import json
import math
import subprocess
from fractions import Fraction

REV = "17a427defdd6b1d084c02b253203027dbef7eb91"
SOURCE = "experiments/three-roles/construct.py"
DIGEST = "7101240572d90dd3ebde47ee9bc78764b68ff1bb0d1c57df6463173634e67945"
MAXIMUM_N = 16_384


def source_bytes():
    content = subprocess.check_output(["git", "show", f"{REV}:{SOURCE}"])
    if hashlib.sha256(content).hexdigest() != DIGEST:
        raise ValueError("Pinned construction digest does not match")
    return content


def posterior_cell(true_role):
    t = Fraction(1, 800)
    a = (1 - 2 * t**2) / (1 + 2 * t**2)
    b = 2 * t / (1 + 2 * t**2)
    s = 1 / (1 + 8 * t)
    share = (Fraction(1, 2), Fraction(1, 4), Fraction(1, 4))[true_role]
    center = (1 - s * a) * share
    offset = s * b * (-1, 0, 1)[true_role]
    return center + offset, center - offset


def errors(n, probabilities):
    """Return mean error and model-conditional errors in plus, minus order."""
    plus, minus = map(float, probabilities)
    plus_errors = []
    minus_errors = []
    plus_log = math.log(plus)
    minus_log = math.log(minus)
    plus_complement = math.log1p(-plus)
    minus_complement = math.log1p(-minus)
    ln_factorial = math.lgamma(n + 1)
    for k in range(n + 1):
        log_choose = ln_factorial - math.lgamma(k + 1) - math.lgamma(n - k + 1)
        plus_weight = k * plus_log + (n - k) * plus_complement
        minus_weight = k * minus_log + (n - k) * minus_complement
        if plus_weight > minus_weight:
            minus_errors.append(math.exp(log_choose + minus_weight))
        else:
            plus_errors.append(math.exp(log_choose + plus_weight))
    plus_error = math.fsum(plus_errors)
    minus_error = math.fsum(minus_errors)
    return (plus_error + minus_error) / 2, plus_error, minus_error


def boundary(probabilities):
    high = 1
    while errors(high, probabilities)[0] > 0.05:
        if high == MAXIMUM_N:
            return None, errors(high, probabilities), None
        high = min(2 * high, MAXIMUM_N)
    low = 0
    while high - low > 1:
        middle = (low + high) // 2
        if errors(middle, probabilities)[0] <= 0.05:
            high = middle
        else:
            low = middle
    return high, errors(high, probabilities), errors(high - 1, probabilities)


def run():
    source_bytes()
    cells = {role: posterior_cell(role) for role in (0, 2)}
    gaps = {abs(plus - minus) for plus, minus in cells.values()}
    if len(gaps) != 1 or not next(iter(gaps)):
        raise ValueError("The two posterior cells must have the same nonzero gap")
    rows = []
    for flip in (Fraction(0), Fraction(1, 1000), Fraction(1, 100)):
        for role, pair in cells.items():
            probabilities = tuple(flip + (1 - 2 * flip) * p for p in pair)
            n, at_threshold, preceding = boundary(probabilities)
            rows.append(
                {
                    "flip": str(flip),
                    "true_role": role,
                    "probabilities": list(map(str, probabilities)),
                    "gap": str(abs(probabilities[0] - probabilities[1])),
                    "n": n,
                    "error": at_threshold,
                    "previous_error": preceding,
                }
            )
    return rows


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
