"""Independently eliminate the offset to find the closed interval of possible drifts."""
from fractions import Fraction as Q
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from pairs import report


def feasible(trial):
    # For each lower line c + k*d and upper line e + j*d
    # require (k - j)*d <= e - c. Include both offset priors.
    lows, highs = [(trial.offset[0], 0)], [(trial.offset[1], 0)]
    for x in trial.anchors:
        k = -Q(x.b, 1000000)
        lows.append((x.a - x.b + x.residual[0], k))
        highs.append((x.a - x.b + x.residual[1], k))
    left, right = trial.drift
    for c, k in lows:
        for e, j in highs:
            if k == j:
                if c > e:
                    return False
            elif k > j:
                right = min(right, Q(e-c, k-j))
            else:
                left = max(left, Q(e-c, k-j))
    return left <= right


if __name__ == '__main__':
    report(feasible)
