"""Reproduce two synthetic group-bootstrap checks. Python 3.12.16, NumPy 2.3.5."""
from fractions import Fraction as F
from itertools import combinations, islice
from math import comb

import numpy as np


def schedule(n):
    rng = np.random.Generator(np.random.PCG64(291230))
    return np.array([rng.integers(n, size=n) for _ in range(5000)])


def tail(n, r, p):
    return sum(comb(n, k) * p**k * (1-p)**(n-k) for k in range(r, n+1))


def boundary():
    # One table per stratum. Rows A, columns B. Correct, wrong, abstain.
    pos = np.array([[13, 1, 1], [2, 1, 2], [2, 1, 2]])
    neg = np.array([[8, 3, 3], [2, 3, 1], [2, 2, 1]])
    for m, diff in [(pos, 2), (neg, -2)]:
        assert m.min() > 0 and m.sum() == 25
        assert m[:2].sum() == m[:, :2].sum() == 20
        assert m[1].sum() - m[:, 1].sum() == diff

    n = 21
    p = F(3, 5)
    assert (2*p-1)/10 == F(1, 50)
    draws = schedule(n)
    # w[i,j] counts copies of group i in replicate j.
    w = np.stack([np.bincount(x, minlength=n) for x in draws]).T.copy()
    w = w.astype(np.int16)
    assert (w.sum(axis=0) == n).all()
    prob = F(0)
    corrected = F(0)
    ideal = F(0)
    examined = 0
    cut = next(r for r in range(n+1) if tail(n, r, p) <= F(1, 20))
    print("Positive groups | layouts | gain above cutoff | all five pass")
    # r=n has constant statistics. Fewer positive groups cannot increase
    # any order statistic of the number of positive groups sampled.
    for r in range(n-1, -1, -1):
        negatives = combinations(range(n), n-r)
        above = passed = total = 0
        while items := list(islice(negatives, 128)):
            plus = n - w[np.asarray(items)].sum(axis=1, dtype=np.int16)
            q = np.partition(plus, (62, 63, 249, 250), axis=1)
            # Zero-based linear quantiles. All four class gains are identical.
            primary = q[:, 249] + 19*q[:, 250] > 12*n
            guards = 41*q[:, 62] + 39*q[:, 63] > 36*n
            valid = np.ptp(plus, axis=1) > 0
            above += int(primary.sum())
            passed += int((primary & guards & valid).sum())
            total += len(items)
        assert total == comb(n, r)
        print(r, total, above, passed)
        examined += total
        mass = passed * p**r * (1-p)**(n-r)
        prob += mass
        if r >= cut:
            corrected += mass
        if above == 0:
            break

    # Infinite-replicate check uses the left inverse of the binomial CDF.
    for r in range(1, n):
        q = F(r, n)
        if 1-tail(n, 13, q) < F(1, 20) and 1-tail(n, 10, q) < F(1, 80):
            ideal += comb(n, r) * p**r * (1-p)**(n-r)
    print("Layouts enumerated:", examined)
    print("Pass at boundary:", prob, f"({float(prob):.8%})")
    print("Ideal percentile:", ideal, f"({float(ideal):.8%})")
    print("Extra exact test: require at least", cut, "positive groups")
    print("With extra test:", corrected, f"({float(corrected):.8%})")
    assert prob == F(45513900767394, 476837158203125)
    assert cut == 17 and corrected == F(17611360588962, 476837158203125)


def regroup():
    # Each table is repeated for target and background under both conditions.
    # Columns 0,1,2 encode correct, wrong and abstain for the given truth.
    draws = schedule(40)
    tables = []
    for spread in [True, False]:
        cells = np.zeros((40, 3, 3), dtype=int)
        for group in range(40):
            for slot in range(10):
                dest = (group+2*slot) % 40 if spread and slot < 7 else group
                shared = 20 <= group < 24 and slot == 0
                a = 2 if slot >= 8 else int(shared or (group < 2 and slot < 7))
                b = 2 if slot in (7, 9) else int(shared or (group == 39 and slot == 0))
                cells[dest, a, b] += 1
        assert (cells[:, :2].sum(axis=(1, 2)) == 8).all()
        assert (cells[:, :, :2].sum(axis=(1, 2)) == 8).all()
        m = cells.sum(axis=0)
        tables.append(m)
        delta = cells[:, 1].sum(axis=1) - cells[:, :, 1].sum(axis=1)
        v = sorted(map(int, delta[draws].sum(axis=1)))
        # Every stratum has 40 * 8 decisions. Growth is minus gain.
        low = F(v[249] + 19*v[250], 20*320)
        high = -F(41*v[62] + 39*v[63], 80*320)
        passed = v[-1] > v[0] and low > F(1, 50) and high < F(1, 100)
        print("Spread" if spread else "Concentrated",
              "gain", F(int(delta.sum()), 320), "lower", low,
              "each upper", high, "pass", passed)
        assert passed == spread
    assert np.array_equal(*tables)
    print("Both designs per truth, correct/wrong/abstain:", (2*m).tolist())
    print("Errors A,B in 1280 decisions each:", 4*m[1].sum(), 4*m[:, 1].sum())


if __name__ == "__main__":
    boundary()
    regroup()
