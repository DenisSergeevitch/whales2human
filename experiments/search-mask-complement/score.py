"""Reconstruct squared-error contrasts from the two repository tables."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from statistics import mean

root = Path(__file__).resolve().parents[2]


def rows(name):
    for line in (root / name).read_text(encoding="utf-8").splitlines():
        if line.startswith("| 201"):
            yield [x.strip().replace("−", "-") for x in line.strip("|").split("|")]


source = {r[0][:10]: r for r in rows("theories/failed/search-braking.md")}
mask = [r for r in rows("experiments/recheck-search-response-pressure-selection/README.md") if len(r) == 4 and len(r[0]) == 10]
assert len(mask) == len(set(r[0] for r in mask)) == 4
eps = F(1, 2000)
bounds = []
flips = []
print("date        kept dropped  kept gap range       dropped gap range (m²)")
for date, total, kept, change in mask:
    tag, _, count, _, history, added = source[date]
    n, k = int(total), int(kept)
    assert total == count and 0 < k < n
    h, a, p = map(F, (history, added, change))
    corners = []
    for dh, da, dp in product((-eps, eps), repeat=3):
        gap = (h + dh) - (a + da)
        inside = gap + (p + dp) * (h + dh) / 100
        outside = (n * gap - k * inside) / (n - k)
        corners.append((gap, inside, outside))
    ranges = [(min(v), max(v)) for v in zip(*corners)]
    bounds.append(ranges)
    (_, _), (lo, hi), (left, right) = ranges
    # Second calculation in integer half-thousandths, direct complement.
    H, A, P = [int(x * 2000) for x in (h, a, p)]
    for weight, size, interval in [(1, 1, (lo, hi)), (-k, n-k, (left, right))]:
        limits = []
        for sign in (-1, 1):
            shift = P + (sign if weight > 0 else -sign)
            factor = 200000 * size + weight * shift
            assert factor > 0
            limits.append(F((H+sign)*factor - (A-sign)*200000*size, 400000000*size))
        assert tuple(limits) == interval
    assert lo * hi > 0 and left * right > 0, "ambiguous"
    flips.append(lo * left < 0)
    print(date, k, n-k, *(f"{float(x):+.6f}" for x in (lo, hi, left, right)))

assert sum(int(r[1]) for r in mask) == 1903
assert sum(int(r[2]) for r in mask) == 1143
for j, expected in enumerate([F('35.546832')-F('35.580636'), F('30.861737')-F('30.875780')]):
    low, high = (mean(b[j][i] for b in bounds) for i in range(2))
    assert low <= expected <= high
print("flips", sum(flips), "after each omission", *(sum(flips)-x for x in flips))
