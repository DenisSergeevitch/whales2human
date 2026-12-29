"""T-4277. Fixed paired yields. Total variation needed to erase the tilt."""

import argparse
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pace  # noqa: E402


def shortest(weights, gap, total, bounded):
    """Assume positive baseline gap. Move mass to smallest gap first."""
    assert sum(weights) == 1
    diff = sum(w*d for w, d in zip(weights, gap, strict=True))
    assert diff > 0
    n = len(weights)
    x = weights.copy()
    lower = [w/2 if bounded else Fraction() for w in weights]
    upper = [w*3/2 if bounded else Fraction(1) for w in weights]
    order = sorted(range(n), key=lambda k: (gap[k], -total[k]))
    i, j = 0, n-1
    while diff > 0 and gap[order[i]] < gap[order[j]]:
        a, b = order[i], order[j]
        slope = gap[b] - gap[a]
        t = min(upper[a] - x[a], x[b] - lower[b], diff / slope)
        x[a] += t
        x[b] -= t
        diff -= slope * t
        i += x[a] == upper[a]
        j -= x[b] == lower[b]
    assert sum(x) == 1 and diff == sum(a*b for a, b in zip(x, gap, strict=True))
    assert all(lo <= w <= hi for lo, w, hi in zip(lower, x, upper, strict=True))
    tv = sum(abs(a-b) for a, b in zip(x, weights, strict=True)) / 2
    remaining = sum(a*b for a, b in zip(x, total, strict=True))
    return x, tv, diff, remaining


def program(w, d, box):
    """Independent optimization. Auxiliary variables majorize positive changes."""
    w, d = np.array(w, float), np.array(d, float)
    n = len(w)
    eye = np.eye(n)
    zeros, ones = np.zeros(n), np.ones(n)
    limits = list(zip(w/2, 1.5*w, strict=True)) if box else [(0, 1)]*n
    result = linprog(np.r_[zeros, ones], A_ub=np.c_[eye, -eye], b_ub=w,
                     A_eq=np.vstack((np.r_[ones, zeros], np.r_[d, zeros])),
                     b_eq=[1.0, 0.0], bounds=limits + [(0, 1)]*n, method="highs")
    if result.status == 2:
        return None
    if not result.success:
        raise ValueError(result.message)
    return result.fun


def report(label, groups):
    """Each group yields a pair of totals per member and a uniform weight."""
    size = sum(map(len, groups))
    weights = [Fraction(len(g), size) for g in groups]
    values = [g.sum(axis=0).tolist() for g in groups]
    gap = [Fraction(a-b, 2*len(g)) for (a, b), g in zip(values, groups, strict=True)]
    total = [Fraction(a+b, 2*len(g)) for (a, b), g in zip(values, groups, strict=True)]
    assert sum(w*d for w, d in zip(weights, gap, strict=True)) == Fraction(19, 396)
    print(label, len(groups), "F>H F<H F=H",
          sum(v > 0 for v in gap), sum(v < 0 for v in gap), gap.count(0))
    print("minimum and maximum signed retention gaps", str(min(gap)), str(max(gap)))
    for box in (False, True):
        x, tv, diff, remaining = shortest(weights, gap, total, box)
        check = program(weights, gap, box)
        name = "bounded" if box else "free"
        if diff:
            assert check is None
            print(name, "cannot erase, minimum gap", str(diff), float(diff))
        else:
            assert check is not None and abs(float(tv) - check) < 1e-10
            print(name, "TV", str(tv), float(tv), "total yield", str(remaining))
            if label == "levels":
                print("attaining weights", *map(str, x))
            if not remaining:
                print("zero mass solution")


def connected(fast, mass):
    """Join donor and host days on the same recorder, including indirect links."""
    days = defaultdict(list)
    for k, g in enumerate(fast):
        row = pace.first(g)
        for col in ["recording", "quiet_recording"]:
            stamp = row[col][:8]
            assert stamp.isdecimal()
            days[row["recorder"], stamp].append(k)
    group = list(range(len(fast)))
    for shared in days.values():
        members = {group[i] for i in shared}
        root = min(members)
        group = [root if k in members else k for k in group]
    labels = sorted(set(group))
    sizes = [group.count(k) for k in labels]
    sums = np.array([mass[np.array(group) == k].sum(axis=(0, 1)) for k in labels])
    rng = np.random.default_rng(4277)
    idx = rng.integers(len(labels), size=(20000, len(labels)))
    draws = sums[idx].sum(axis=1)
    valid = draws.sum(axis=1) > 0
    s = draws[valid, 0] / draws[valid].sum(axis=1)
    omitted = sums.sum(axis=0) - sums
    shares = omitted[:, 0] / omitted.sum(axis=1)
    print("components, largest, defined draws", len(labels), max(sizes), len(s))
    print("component interval", *np.percentile(s, [2.5, 97.5]))
    print("component omissions", shares.min(), shares.max())


def tests():
    w = [Fraction(1, 3)]*3
    d = [Fraction(k) for k in (-1, 1, 2)]
    y = [Fraction(k) for k in (1, 1, 2)]
    assert shortest(w, d, y, False)[1] == Fraction(2, 9)
    assert shortest(w, d, y, True)[2] == Fraction(1, 6)
    d = [Fraction(k) for k in (1, 0, 0)]
    y = [Fraction(k) for k in (1, 0, 2)]
    assert shortest(w, d, y, False)[3] > 0
    assert not shortest(w, d, d, False)[3]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path)
    tests()
    fast, _ = pace.design(parser.parse_args().table)
    mass = pace.support_after_cut(pace.array(fast, False, 20))[:, 2:, :]
    sites = np.array([pace.first(g)["recorder"] for g in fast])
    by_site = [mass[sites == k].reshape((-1, 2)) for k in sorted(set(sites))]
    levels = mass.transpose(1, 0, 2)
    for d, group in zip(pace.GRID, levels, strict=True):
        v = group[:, 0] - group[:, 1]
        print("level", d, "full-only half-only neither both paired assessments",
              v[v > 0].sum(), -v[v < 0].sum(), group[group[:, 0] == 0, 1].size*2 + v[v < 0].sum(),
              group[group[:, 0] > 0, 1].sum())
    report("levels", levels)
    report("donors", mass)
    report("recorders", by_site)
    report("cells", mass.reshape((-1, 1, 2)))
    connected(fast, mass)


if __name__ == "__main__":
    main()
