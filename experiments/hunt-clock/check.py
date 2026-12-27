"""Public checks for T-2729. Use python3 -I check.py, no data files."""
import itertools
from pathlib import Path
from types import SimpleNamespace
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clock import bounds, rank_range
from gates import minima
from runs import reconstruct


def orders(lo, hi):
    """A proposed order must admit nondecreasing values, ties allowed."""
    scores = []
    for order in itertools.permutations(range(len(lo))):
        j = list(order)
        if np.all(np.maximum.accumulate(lo[j]) <= hi[j]):
            r = np.argsort(j).astype(float)
            r = (r-r.mean()) / r.std()
            scores.append(np.mean(r[1:]*r[:-1]))
    return min(scores), max(scores)


def main():
    # Flat observations 100 apart in time. Each extreme changes 4 m/s.
    x, lo, hi, status = bounds([0, 100], [150, 150])
    assert status == "ok" and np.allclose([x, lo, hi], [150, 49, 251])
    assert bounds([0, 600], [100, 300])[0] >= 200
    assert bounds([0, 5, 10], [55, np.nan, 55])[0] == 55
    assert bounds([0, 1], [np.nan, 10])[-1] == "endpoint"
    assert bounds([0, 1], [10, 17])[-1] == "conflict"
    assert bounds([0, 1, 2], [10, 15, 21])[-1] == "conflict"
    assert bounds([0, 1], [10, 16])[-1] == "ok"
    assert bounds([0, 100], [1, 1])[1] == 0
    # Same path at two rates, exactly the same time median.
    for n, expected in ((2000, 576), (400, 624)):
        t = np.r_[np.linspace(0, 600, n+1), np.linspace(600, 1200, 2401-n)[1:]]
        d = 540 + t/10
        h, = reconstruct("test", t, d)
        assert h.all == expected and np.isclose(h.linear, 600) and h.lo < 600 < h.hi
    rng = np.random.default_rng(24)
    for n in range(2, 8):
        for _ in range(6):
            a = rng.integers(0, 10, n)
            b = a + rng.integers(0, 5, n)
            lo, hi, exact = rank_range(a, b)
            assert exact and np.allclose([lo, hi], orders(a, b))
            x, y, exact = rank_range(a, b, budget=0)
            assert not exact and x <= lo+1e-10 and y >= hi-1e-10
    # First qualifying run is dropped even when an uncertain earlier one
    # changes which run is first. Four retained runs are necessary.
    group = [SimpleNamespace(lo=l, hi=h, whole=True)
             for l, h in [(190, 205), (201, 220), (245, 260), (230, 240), (250, 310)]]
    assert set(minima(group)[0]) == {0, 4}
    print("OK")


if __name__ == "__main__":
    main()
