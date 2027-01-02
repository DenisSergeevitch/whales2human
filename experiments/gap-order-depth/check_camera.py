"""Recount the nominal camera grid after camera.py verifies the six new inputs."""

import sys
from fractions import Fraction
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check
import check_transfer

PAIRS = [
    ("sw14_106a", "sw14_106b", 1289800),
    ("sw14_114a", "sw14_114b", 428600),
    ("sw15_100a", "sw15_100b", 275100),
]


def fit_curve(path, folder):
    ratios = []
    rows = check.rebuild(path, folder, ratios=ratios)
    day, side, _, x, _, h, y = map(np.array, zip(*rows))
    w = check.weights_for(day, side)
    r = y - check.predict(day, x, h, y)
    q = np.array([Fraction(a) / Fraction(b) for a, b in ratios])
    knots = {0.0: 0.0}
    for arm in [1, -1]:
        keep = (q - 1) * arm > 0
        levels, idx = np.unique(arm * q[keep], return_inverse=True)
        a = np.r_[0, np.cumsum(np.bincount(idx, weights=w[keep]))]
        b = np.r_[0, np.cumsum(np.bincount(idx, weights=(arm * w * r)[keep]))]
        # At i, maximize over starts <= i the minimum mean ending at or after i.
        av = np.full((len(levels), len(levels)), np.inf)
        i, j = np.triu_indices(len(levels))
        av[i, j] = (b[j + 1] - b[i]) / (a[j + 1] - a[i])
        right = np.minimum.accumulate(av[:, ::-1], axis=1)[:, ::-1]
        for i, level in enumerate(levels):
            knots[np.log(float(arm * level))] = arm * max(0, right[: i + 1, i].max())
    grid, values = zip(*sorted(knots.items()))
    return lambda x: np.interp(x, grid, values)


def main(path, folder):
    baseline, curve = check_transfer.model(path, folder), fit_curve(path, folder)
    marks = check.read_marks(path, PAIRS)
    losses = []
    for a, b, offset in PAIRS:
        directions, traces = [], []
        for j, phase in [(0, offset // 100 % 40), (1, 0)]:
            selected = {t: marks[t] for t in (a, b)}
            rows = check.rebuild(
                path, folder, marks=selected, phase=phase, deployments=[(a, b, offset)]
            )
            err, cross = [], []
            for _, listener, _, x, s, h, y in rows:
                if listener == j:
                    traces.append((j, s, x, y))
                    f = baseline(x)
                    g = curve(s * x[39])
                    cross.append(g * (y - f))
                    err.append(
                        (np.array([h, f, f + g, f - g, f + s / 2, f - s / 2]) - y) ** 2
                    )
            print(a, j, len(err), "cross", np.mean(cross))
            directions.append(np.mean(err, axis=0))
        check.timing(a, traces)
        losses.append(np.mean(directions, axis=0))
    total = np.average(losses, axis=0, weights=[2, 1, 1])
    print(np.array(losses), total)
    np.testing.assert_allclose(
        total,
        [4.66319832, 4.27459363, 4.55843498, 4.37280614, 4.48078686, 4.56840039],
        atol=1e-7,
        rtol=0,
    )


if __name__ == "__main__":
    main(*sys.argv[1:])
