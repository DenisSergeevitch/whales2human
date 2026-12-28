"""Exact finite ratio extrema. Each deployment can choose its own phase."""
from dataclasses import dataclass

import numpy as np


@dataclass
class Panel:
    key: np.ndarray
    weeks: np.ndarray
    n: np.ndarray            # rows are phases, columns are weeks
    d: np.ndarray            # change in active five-second bins

    def subset(self, rows, cols):
        return Panel(self.key[rows], self.weeks[cols],
                     self.n[rows][:, cols], self.d[rows][:, cols])

    def at(self, key):
        i = self.key.searchsorted(key, side="right") - 1
        return self.n[i], self.d[i]


def panel(events):
    """Sum changes at simultaneous boundaries before forming any ratios."""
    key, week, count, change = np.concatenate(events).T
    times, i = np.unique(key, return_inverse=True)
    weeks, j = np.unique(week, return_inverse=True)

    def accumulate(x):
        a = np.zeros((len(times), len(weeks)), np.int64)
        np.add.at(a, (i, j), x)
        return a.cumsum(axis=0)

    n, d = accumulate(count), accumulate(change)
    assert not np.any(n < 0) and np.all(abs(d) <= 12*n)
    use = np.r_[True, np.any((n[1:] != n[:-1]) | (d[1:] != d[:-1]), axis=1)]
    return Panel(times[use], weeks, n[use], d[use])


def blocks(data):
    """Split when a week enters or leaves the bootstrap population."""
    mask, group = np.unique(data.n > 0, axis=0, return_inverse=True)
    return [data.subset(group == j, cols) for j, cols in enumerate(mask)]


def draw_counts(k):
    rng = np.random.default_rng(0)
    draws = rng.integers(0, k, size=(4000, k))
    # Include the unresampled point as row zero.
    result = np.ones((4001, k), np.int64)
    result[1:] = 0
    np.add.at(result[1:], (np.arange(4000)[:, None], draws), 1)
    return result


def ratios(arrays, high):
    """One row per sample. Each pair is (cases, net bins) over its own choices."""
    m = len(arrays[0][0])
    parts = np.arange(m)
    x, y = np.zeros(m, np.int64), np.ones(m, np.int64)
    # The integer objective separates by deployment. Starting from any
    # ratio, after one update the chosen feasible ratio can only improve
    # until a zero objective is attained (a finite set of ratios).
    while True:
        a, b = np.zeros_like(x), np.zeros_like(y)
        which = []
        for n, d in arrays:
            diff = d*y[:, None] - n*x[:, None]
            idx = diff.argmax(1) if high else diff.argmin(1)
            which.append(idx)
            a += d[parts, idx]
            b += n[parts, idx]
        if np.any(b <= 0):
            raise ValueError("Empty ratio in week sample")
        if np.array_equal(a*y, b*x):
            return 100*a/(12*b), which
        x, y = a, b


def fixed(panels, keys):
    n, d = (np.concatenate(v) for v in zip(*(p.at(k) for p, k in zip(panels, keys))))
    present = n > 0
    w = draw_counts(present.sum())
    scores = 100*(w @ d[present]) / (12*(w @ n[present]))
    limits = np.percentile(scores[1:], [2.5, 97.5])
    return (int(n.sum()), int(present.sum()), float(scores[0]), *map(float, limits))


def envelope(panels):
    """An outer bound for every fixed pair of phases in one support block."""
    weeks = np.concatenate([p.weeks for p in panels])
    assert np.all(weeks[1:] > weeks[:-1])
    weights = draw_counts(len(weeks))
    low, high = [], []
    extrema = []
    # Keep memory bounded even for many cells. Compress repeated states
    # within each deployment before entering this routine.
    for first in range(0, len(weights), 64):
        arrays = []
        for p in panels:
            w = weights[first:first+64, weeks.searchsorted(p.weeks)]
            arrays.append((w @ p.n.T, w @ p.d.T))
        for side, values in enumerate((low, high)):
            scores, which = ratios(arrays, side)
            values.extend(scores)
            if first == 0:
                extrema.append(tuple(int(p.key[i[0]]) for p, i in zip(panels, which)))
    return (low[0], high[0], np.percentile(low[1:], 2.5),
            np.percentile(high[1:], 97.5), extrema)


def common(panels):
    times = np.unique(np.concatenate([p.key for p in panels]))
    n = sum(p.at(times)[0].sum(1) for p in panels)
    d = sum(p.at(times)[1].sum(1) for p in panels)
    score = 100*d/(12*n)
    return score.min(), score.max()
