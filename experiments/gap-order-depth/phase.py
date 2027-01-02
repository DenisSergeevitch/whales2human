"""Post-review T-4599 sensitivity to window origin at the same relative alignment."""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check
import score


def run(data, tags, phase, shift=0):
    rows = score.cases(data, tags, phase=phase, shift=shift, verbose=False)
    day, side, _, x, h, sign, y = map(np.array, zip(*rows))
    groups = score.GROUP[day]
    subsets = [(day == d) & (side == j) for d in range(5) for j in (0, 1)]
    counts = [int(q.sum()) for q in subsets]
    assert min(counts) > 0

    def aggregate(values):
        by_side = np.array([values[q].mean(0) for q in subsets])
        by_day = 0.5 * (by_side[::2] + by_side[1::2])
        return np.array([by_day[score.GROUP == g].mean(0) for g in range(1, 5)])

    def residual(features):
        r = y - h
        for g in range(1, 5):
            fit = groups != g
            r[~fit] -= score.ridge(features, y - h, fit)
        return r

    r = residual(x)
    stats = aggregate(
        np.column_stack((sign * r, r**2, (r - 0.5 * sign) ** 2, (r + 0.5 * sign) ** 2))
    )
    print(phase, shift, len(y), *counts, *(f"{v:.7f}" for v in stats.mean(0)))
    if phase == shift == 0:
        print(
            "signed means B first / B second",
            np.array([(sign[q] * r[q]).mean() for q in subsets]).reshape(-1, 2),
        )
        print("groups and SE", stats[:, 0], stats[:, 0].std(ddof=1) / 2)
        lagged = []
        for lag in range(1, 21):
            moved = sign.copy()
            for q in subsets:
                moved[q] = np.roll(sign[q], lag)
            lagged.append(aggregate(moved * r).mean())
        print("rotation range", min(lagged), max(lagged))
        reduced = residual(x[:, :26])
        print(
            "no A bins",
            aggregate(np.column_stack((reduced**2, (reduced - 0.5 * sign) ** 2))).mean(0),
        )
    return stats.mean(0)


def wearers(data, tags, shift, strict):
    """Known repeated wearers join groups 1, 3 and 4. Only group 2 is left."""
    rows = score.cases(data, tags, shift, strict, verbose=False)
    day, side, _, x, h, s, y = map(np.array, zip(*rows))
    assert list(score.DAYS) == ["sw14_119", "sw15_061", "sw15_078", "sw15_090", "sw15_091"]
    counts = np.bincount(2 * day + side, minlength=10)
    assert min(counts) > 0
    if not shift and not strict:
        assert min(counts.reshape(5, 2).sum(1)) >= 40
    second = day == 1
    f = h.copy()
    for train in (second, ~second):
        f[~train] += score.ridge(x, y - h, train)
    # Independent least squares, taking 061 as one fold, all other days as another.
    other = check.predict(second.astype(int), x, h, y)
    np.testing.assert_allclose(f, other, atol=1e-10, rtol=0)
    rotated = s.copy()
    for k in range(10):
        keep = 2 * day + side == k
        rotated[keep] = np.roll(s[keep], 1)
    losses = (np.array([h, f, f + s / 2, f - s / 2, f + rotated / 2]) - y) ** 2
    stats = np.vstack([losses, s * (y - f), s * s])
    w = check.weights_for(day, side)
    a, b = [stats[:, m] @ (w[m] / w[m].sum()) for m in (second, ~second)]
    print("wearer split", shift, strict, second.sum(), (~second).sum())
    score.report("061", a)
    score.report("linked", b)
    score.report("four groups", stats @ w)
    score.report("two components", (a + b) / 2)


if __name__ == "__main__":
    data = score.read(Path(sys.argv[1]))
    tags = score.records(sys.argv[2])
    print("origin offset-change n directions(10) signed_mean history ordered reverse")
    phases = np.array([run(data, tags, i) for i in range(0, 40, 2)])
    print(
        "negative, mean, min, max",
        (phases[:, 0] < 0).sum(),
        phases[:, 0].mean(),
        phases[:, 0].min(),
        phases[:, 0].max(),
    )
    print("ordered beats history", (phases[:, 2] < phases[:, 1]).sum())
    for origin in (0, -2):
        run(data, tags, origin, -2)
    for shift, strict in [(0, False), (-2, False), (2, False), (0, True)]:
        wearers(data, tags, shift, strict)
