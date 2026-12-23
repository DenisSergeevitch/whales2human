"""T-300. Does within-dive timing carry the small 2019 improvement?"""
from itertools import product
from pathlib import Path
import sys

import numpy as np
import pandas as pd

from . import buzz_ffi as ffi
from . import buzz_level as level


def compare(out, tracks):
    dives = {}
    for who, (_, d, _, flags, rows, _) in tracks.items():
        groups = np.cumsum(~np.isfinite(d) | (d < 20))
        for i in range(2, len(d)):
            dives[rows[i]] = groups[i], flags[i-2], flags[i-1]
    data = out.copy()
    data[["dive", "first", "second"]] = np.array([dives[r] for r in data.b_row])
    data["down"] = data["last"] > 0

    w = level.weights(data)
    print("original", len(data), data.y.sum(), w @ data.B_only_loss, w @ data.cue_loss)
    keys = ["B", "dive", "down", "first", "second"]
    for cols in [keys[:2], keys[:3], keys]:
        groups = data.groupby(cols)
        p = groups.z.transform("mean")
        movable = (p > 0) & (p < 1)
        expected = np.zeros(len(data))
        for value in (0, 1):
            v = data.base + level.WEIGHT*(value-data.q)
            expected += ((p if value else 1-p)*(np.logaddexp(0, v)-v*data.y)).to_numpy()

        # Directly enumerate every rotation in each group separately.
        actual = 0.
        for _, g in groups:
            odds = g.history/(1-g.history)
            per_shift = []
            for k in range(len(g)):
                r = odds*1.5**(np.roll(g.z, k)-g.q)
                per_shift.append(-w[g.index] @ np.log(np.where(g.y, r/(1+r), 1/(1+r))))
            actual += np.mean(per_shift)
        np.testing.assert_allclose(actual, w @ expected, rtol=0, atol=1e-10)
        print(cols, "movable", movable.sum(), data.y[movable].sum(), "mean", actual)
        for k in data.pair.unique():
            subset = data.pair != k
            print("omit", k, level.weights(data[subset]) @ (expected[subset]-data.cue_loss[subset]))
        level.rotate(data.assign(hour=groups.ngroup()))


def recency(data, tracks):
    """Choose one lag per date, keeping A's same five flags on every decision."""
    lookup = {(a, row): z for a, (_, _, _, flags, rows, _) in tracks.items()
              for row, z in zip(rows, flags)}
    flags = np.array([[lookup[r.A, r.cue_row-k] for k in range(5)]
                      for r in data.itertuples()])
    np.testing.assert_array_equal(flags[:, 0], data.z)
    np.testing.assert_array_equal(flags[:, 1:].mean(axis=1), data.older)
    varied = np.ptp(flags, axis=1) > 0
    print("varying", varied.sum(), "turns", data.y[varied].sum(), "of", len(data))
    values = np.column_stack([flags, flags.mean(axis=1)])
    v = data.base.to_numpy()[:, None] + level.WEIGHT*(values-data.q.to_numpy()[:, None])
    losses = np.logaddexp(0, v) - v*data.y.to_numpy()[:, None]
    np.testing.assert_allclose(losses[:, 0], data.cue_loss, rtol=0, atol=1e-12)
    scores = []
    for key, g in data.groupby("pair"):
        row = level.weights(g).to_numpy() @ losses[g.index]
        scores.append(row)
        print("lags", key, *row)
    avg = np.mean(scores, axis=0)
    print("lags mean", *avg, "B", level.weights(data) @ data.B_only_loss)
    n = sum(np.mean(combo) <= avg[0]+1e-12 for combo in product(*(s[:5] for s in scores)))
    print("lag choices as good", n, "of", 5**len(scores))
    gain = np.array([s[5]-s[0] for s in scores])
    print("omit fraction minus cue", *((gain.sum()-gain)/(len(scores)-1)))


if __name__ == "__main__":
    modern, early = ffi.inputs(*map(Path, sys.argv[1:]))
    for gap, black in [(3, False), (6.1, True)]:
        data = pd.concat([ffi.analyze(*src, gap, black, 0, False) for src in (modern, early)],
                         ignore_index=True)
        for prior in [False, True]:
            parts = [level.forecast(t, v) for t, v in ffi.split(data, prior, True)]
            out = pd.concat(parts[:-1], ignore_index=True)
            compare(out, modern[0])
            recency(out, modern[0])
            recency(parts[-1].reset_index(drop=True), early[0])
