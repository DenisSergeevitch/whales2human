"""Retain the entire scored panel, refusing every gain on unanchored issues."""

import argparse
import sys
from math import fsum, isclose, sqrt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit import fmt, load, weights
from challenge import minratio


def score(rows, ys):
    hs, ps = [], []
    for r, z, w in zip(rows, ys, weights(rows), strict=True):
        h = w * (r.H - z) ** 2
        p = w * (r.P - z) ** 2
        hs.append(h)
        ps.append(p if r.x is not None else max(h, p))
    return fsum(hs), fsum(ps)


def free_sizes(rows):
    anchor = [r.x if r.x is not None else r.y for r in rows]
    h, p = score(rows, anchor)
    w = weights(rows)
    budget = fsum(t * (r.y - z) ** 2 for r, t, z in zip(rows, w, anchor, strict=True))
    paired = [
        (weight, r.P - r.H, r.H - r.x)
        for r, weight in zip(rows, w, strict=True)
        if r.x is not None
    ]
    steer = fsum(t * b * b for t, _, b in paired)
    if not paired or (h <= steer <= budget):
        raise ValueError("need positive denominator and at least one measured step")
    # Reduces the squared norm of the adversarial direction to a quadratic.
    aa = fsum(t * a * a for t, a, _ in paired)
    ab = fsum(t * a * b for t, a, b in paired)

    def margin(q):
        norm2 = max(0.0, aa + 2 * q * ab + q * q * steer)
        return (h - p) - q * (h + budget) - 2 * sqrt(budget * norm2)

    if margin(0) < 0:
        return None
    low, high = 0.0, 1.0
    for _ in range(60):
        q = (low + high) / 2
        if margin(q) > 0:
            low = q
        else:
            high = q
    q = (low + high) / 2
    v = [r.P - r.H + q * (r.H - r.x) if r.x is not None else 0.0 for r in rows]
    if not any(v):
        v = [float(r.x is not None) for r in rows]
    factor = sqrt(budget / fsum(t * g * g for t, g in zip(w, v, strict=True)))
    ys = [z - factor * g for z, g in zip(anchor, v, strict=True)]
    cost = fsum(t * (z - y) ** 2 for t, z, y in zip(w, anchor, ys, strict=True))
    base, plus = score(rows, ys)
    if not isclose(q, 1 - plus / base, abs_tol=1e-9) or not isclose(
        cost, budget, abs_tol=1e-7
    ):
        raise ValueError("bad free-size certificate")
    return q


def assess(rows):
    h, p = score(rows, [r.y for r in rows])
    fixed, z = minratio(rows, refuse=True)
    b, s = score(rows, z)
    if not isclose(fixed, 1 - s / b, abs_tol=1e-9):
        raise ValueError("bad sign certificate")
    return 1 - p / h, fixed, free_sizes(rows)


def report(label, rows):
    a, b, c = assess(rows)
    print(
        label,
        len(rows),
        fmt(100 * a, 100 * b),
        fmt(100 * c) if c is not None else "no positive certificate",
    )


def main(path):
    obs = [r for r, k in load(path) if r.y is not None]
    uncertain = [r for r in obs if r.x is None]
    if (len(obs), len(uncertain)) != (2085, 187):
        raise ValueError("unexpected cohort")
    print(
        "refused wins",
        sum(abs(r.P - r.y) < abs(r.H - r.y) for r in uncertain),
        "of",
        len(uncertain),
    )
    print("omit rows actual_pct sign_floor_pct energy_floor_pct")
    report("none", obs)
    for block in sorted({r.block for r in obs}):
        report(block, [r for r in obs if r.block != block])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("issued", type=Path)
    main(parser.parse_args().issued)
