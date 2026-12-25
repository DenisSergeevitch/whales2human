"""Post hoc T-1006 check. Vary only the starting minute on each recipient."""

import itertools
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean

import numpy as np


def main(report):
    rows = defaultdict(list)
    for line in report.read_text().splitlines():
        if line.startswith("row "):
            _, group, phase, _, _, b, _, _, _, x, outcome, _, base, q, _, saved = line.split()
            e = int(outcome[0]) - int(outcome[1]) - float(base)
            r = int(x) - float(q)
            rows[group, b, int(phase)].append((e*e, 2*e*r, r*r, float(saved)))
    groups = sorted({g for g, _, _ in rows})
    tags = sorted({b for _, b, _ in rows})
    assert groups == ["241", "245", "255", "259"] and len(tags) == 8 and len(rows) == 16
    grids = []
    for bits in itertools.product((0, 1), repeat=len(tags)):
        picked = dict(zip(tags, bits))
        scores = []
        for g in groups:
            chosen = [r for (pair, b, k), data in rows.items() if pair == g and picked[b] == k
                      for r in data]
            scores.append(np.mean(chosen, axis=0))
        grids.append(scores)
    base, linear, quadratic, gain = np.moveaxis(np.asarray(grids), -1, 0)
    np.testing.assert_allclose(gain, .1*linear-.01*quadratic, atol=1e-11, rtol=0)
    saved = gain.mean(axis=1)
    w = np.maximum(0, linear.mean(axis=1))/(2*quadratic.mean(axis=1))
    best = w*w*quadratic.mean(axis=1)
    print("even / odd / odd without 259", saved[0], saved[-1], mean(gain[-1, :3]))
    print("mean of two grids", (saved[0]+saved[-1])/2)
    print("grids", len(saved), "min/max gain", saved.min(), saved.max(),
          "positive", (saved > 0).sum(), "win >=3", ((gain > 0).sum(axis=1) >= 3).sum())
    for name, result in [("fixed", saved), ("optimized", best)]:
        fraction = result / base.mean(axis=1)
        print(name, "best relative gain", fraction.max(), "at least 1%", (fraction >= .01).sum())
    # A pair improves only for 0 < w < linear/quadratic. Relax the
    # strict upper end to bound the maximum with three improving pairs.
    limit = np.sort(linear/quadratic, axis=1)[:, -3].clip(min=0)
    constrained = np.minimum(w, limit)
    bound = constrained * (linear.mean(axis=1)-constrained*quadratic.mean(axis=1))
    fraction = bound/base.mean(axis=1)
    print("three wins possible", (limit > 0).sum(), "upper bound on relative gain",
          fraction.max(), "at least 1%", (fraction >= .01).sum())
    for g, col in zip(groups, gain.T):
        print(g, "range", col.min(), col.max())


if __name__ == "__main__":
    main(Path(sys.argv[1]))
