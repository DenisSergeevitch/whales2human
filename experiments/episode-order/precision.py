"""Additional (post hoc) simulation precision check. No change to either decision."""
from fractions import Fraction as Q
import math
from pathlib import Path


def lower(n, var, gap):
    """Lower bound on log product for one of the two signs."""
    return n * gap / 8 - (n * gap*gap + (n-1) * var) / 64


def check():
    n = 32768
    # Inversion uses monotonicity on [0,4], even at the maximum possible variance.
    for var in (Q(0), Q(4*n, n-1)):
        assert lower(n, var, 0) <= lower(n, var, 1) <= lower(n, var, 4)
    for y in (Q(-1, 2), Q(0), Q(1, 2)):
        assert math.log1p(y) >= float(y-y*y)
    # The first six terms already show exp(5) > 80.
    assert sum(Q(5**k, math.factorial(k)) for k in range(6)) > 80
    gap, sd, rounding = Q("0.0015"), Q("0.046"), Q("0.0000001")
    assert lower(n, sd*sd, gap) > 5
    lines = (Path(__file__).with_name("checks.txt")).read_text(encoding="utf-8").splitlines()
    assert sum(f"complete {n}/{n}" in s for s in lines) == 2
    stats = [line.split() for line in lines if line.startswith("E ") and " MCSE " in line]
    assert len(stats) == 2
    print("Fixed bound on simulation means only, after reading the results")
    for s in stats:
        assert s[2] == "residual" and s[4] == "SD"
        assert Q(s[5]) + rounding < sd
        mid = Q(s[3])
        lo = math.floor((mid-gap-rounding) * 10000)
        hi = math.ceil((mid+gap+rounding) * 10000)
        print(f"residual interval {lo/10000:.4f} to {hi/10000:.4f}")


if __name__ == "__main__":
    check()
