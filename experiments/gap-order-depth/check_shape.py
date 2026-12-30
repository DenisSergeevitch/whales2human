"""Reconstruct the numerical ceiling with a separate solver and rational pooling."""

import sys
from collections import Counter
from fractions import Fraction as F
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check


def curve_gain(records, anchored=True):
    # q<1 is reflected onto a separate positive arm. q=1 must get zero.
    totals = {}
    for q, r, w in records:
        if anchored and q == 1:
            continue
        if anchored and q < 1:
            q, r = -q, -r
        mass, amount = totals.get(q, (0, 0))
        totals[q] = mass + w, amount + r * w
    arms = (False, True) if anchored else (False,)
    saved = F(0)
    for left in arms:
        blocks = []
        for q in sorted(totals):
            if (q < 0) != left:
                continue
            w, r = totals[q]
            while blocks and blocks[-1][1] * w >= r * blocks[-1][0]:
                a, b = blocks.pop()
                w, r = w + a, r + b
            blocks.append((w, r))
        saved += sum(r * r / w for w, r in blocks if not anchored or r > 0)
    return saved


def rebuild(path, folder, marks, phase):
    ratios = []
    rows = check.rebuild(path, folder, phase=phase, marks=marks, ratios=ratios)
    day, side, _, x, _, h, y = map(np.array, zip(*rows))
    counts = Counter(zip(day, side))
    assert len(counts) == 10 and min(Counter(day).values()) >= 40
    errors = [y - check.predict(day, design, h, y) for design in (x, x[:, :26])]
    for (a, b), d, j, r, small in zip(ratios, day, side, *errors, strict=True):
        w = F(1, (8 if d < 3 else 16) * counts[d, j])
        yield F(a) / F(b), F(float(r)), w, min(d + 1, 4), F(float(small))


def gains(rows):
    return np.array(
        [
            curve_gain(rows),
            curve_gain(rows, False),
            curve_gain(((q, -r, w) for q, r, w in rows), False),
        ],
        dtype=object,
    )


def report(rows, expected=None, saved=None):
    if saved is None:
        saved = gains(rows)
    loss = sum(w * r * r for _, r, w in rows)
    values = [float(100 * v / loss) for v in saved]
    if expected is not None:
        print(len(rows), values, flush=True)
        np.testing.assert_allclose(values, expected, atol=1e-6, rtol=0)
    return saved


def main(path, folder):
    marks = check.read_marks(path, check.PAIRS)
    rows, reduced, groups = [], [], []
    separate = np.array([F(0)] * 3)
    for phase in range(40):
        part = []
        for q, r, w, group, small in rebuild(path, folder, marks, phase):
            part.append((q, r, w))
            reduced.append((q, small, w))
            groups.append(group)
        assert sum(w for _, _, w in part) == 1
        separate += report(
            part, [3.4516719, 3.5479011, 0.7703818] if phase == 0 else None
        )
        rows.extend(part)
    assert len(rows) == 28091
    common = report(rows, [0.0542803, 0.0712138, 0.0892909])
    report(rows, [0.99549286, 1.04363733, 1.07341386], separate)
    assert all(common <= separate)
    for group, expected in enumerate(
        [
            [0.1938340, 0.3924753, 0.3569131],
            [0.0643357, 0.0644046, 0.2003262],
            [0.0970914, 0.0971998, 0.0813161],
            [0.1077926, 0.1111888, 0.1192737],
        ],
        1,
    ):
        report([row for row, g in zip(rows, groups) if g != group], expected)
    report(reduced, [0.0533407, 0.0649169, 0.1029314])


if __name__ == "__main__":
    main(*sys.argv[1:])
