"""Recount starts and regular-click exposure, then check group forecasts and shifts."""
from collections import defaultdict
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.interpolate import interp1d

audit = runpy.run_path(str(Path(__file__).with_name("check.py")))


def recount(tables):
    totals = np.zeros((3, 27, 30), int)
    edges = np.linspace(150, 900, 31)
    for i, (w, dive, e) in enumerate(zip(*tables)):
        tags = dive.depth_data.flatten()
        times = dive.dive_start.item()+np.arange(len(tags))/dive.depth_fs.item()
        idx = np.isfinite(tags)
        depth = interp1d(times[idx], tags[idx], bounds_error=False)
        valid = np.isfinite(e.CLclean.flatten())
        clean = e.CLclean.flatten()[valid]
        regular = w.CLreg.flatten()
        targets = []
        for mark in e.prey.ravel():
            if np.ndim(mark) == 2 and mark.shape[0] > 0 and mark.shape[1] == 3:
                stamp, lag = mark[0, :2]
                matches = np.flatnonzero(abs(clean-stamp) <= .001)
                if len(matches) == 1 and lag > 0 and matches[0]+1 < len(clean):
                    start, end = clean[matches[0]:matches[0]+2]
                    if start+.001 < stamp+lag < end-.001 and start in regular:
                        targets.append(start)
        for j, x in enumerate((targets, list(set(targets)), regular)):
            y = depth(x)
            totals[j, i] = np.histogram(y[y < 900], bins=edges)[0]
    return totals


def check_groups(cells, x, y, n):
    total = 0
    grand = np.mean(y[:, :n], axis=1)
    coarse = None
    estimates = audit["forecasts"](cells, x, y, n)
    for group, (ordinary, added, miss, skip) in zip(cells, estimates, strict=True):
        by_class = defaultdict(list)
        by_cue = defaultdict(list)
        for i in range(n):
            by_class[group[i]].append(y[:, i])
            by_cue[group[i], x[i]].append(y[:, i])
        ordinary2, added2 = [], []
        for j in range(n, len(group)):
            label = group[j]
            fallback = grand if coarse is None else coarse[j-n]
            baseline = np.mean(by_class[label], axis=0) if by_class[label] else fallback
            split = min(len(by_cue[label, k]) for k in (False, True)) >= 5
            actual = np.mean(by_cue[label, x[j]], axis=0) if split else baseline
            ordinary2.append(baseline)
            added2.append(actual)
            assert skip[j-n] != split and miss[j-n] == (len(by_class[label]) == 0)
            total += 1
        if coarse is None:
            coarse = ordinary2
        assert np.allclose(ordinary.T, ordinary2, rtol=0, atol=1e-9)
        assert np.allclose(added.T, added2, rtol=0, atol=1e-9)
    return total


def main():
    tables = audit["load"](Path(sys.argv[1]))
    a, b, c, _ = audit["profile"](tables)
    assert np.array_equal(np.stack([a, b, c]), recount(tables))
    print("exact by-dive bin counts", 3*a.size)
    _, probabilities = audit["weights"](a, c)
    cases = 0
    for w, p in enumerate(probabilities):
        rng = np.random.default_rng([13500, w, 0])
        cells, cues, y, sign = audit["draw"](rng, p, 6144)
        for x in cues:
            base = audit["outcomes"](y, sign, x, 0)
            plant = audit["outcomes"](y, sign, x, 1)
            assert np.array_equal(base, y) and (plant[0] > 0).all()
            assert np.allclose((base-plant)[:, ~x], 0)
            assert np.allclose(base[0, x]-plant[0, x], 4)
            assert np.allclose((base[1, x]-plant[1, x])*sign[x], 6)
            for truth in [base, plant]:
                cases += check_groups(cells, x, truth, 4096)
    print("plant offsets and controls agree")
    print("pairs of held predictions matched by direct grouping", cases)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions required")
    main()
