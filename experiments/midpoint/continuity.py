"""Retrospective guard against assigning a pulse to the next or previous cycle."""

from math import dist

import numpy as np


def outside(path, reference, marks):
    lo, hi = reference[0].time, reference[-1].time
    return np.array(
        [
            m.time
            for m in marks
            if (lo - 8 <= m.time < lo or hi < m.time <= hi + 8)
            and m.corroboration is not None
            and dist(m.feature, path.end.feature) <= 0.105
        ]
    )


def support(t, packet, candidates, peaks, period):
    """Number of exterior reference marks near the extrapolated delay at each tolerance."""
    x = np.array([m.time for m in packet])
    y = np.array(candidates) - x
    xc = x - x.mean()
    drift = y @ xc / (xc @ xc)
    predicted = t + y.mean(axis=1)[:, None] + (t - x.mean()) * drift[:, None]
    all_times = np.concatenate((predicted, predicted[0:1] - period, predicted[0:1] + period))
    z = np.r_[-np.inf, peaks, np.inf]
    k = np.searchsorted(z, all_times)
    residual = np.minimum(abs(z[k - 1] - all_times), abs(z[k] - all_times))
    return [np.sum(residual <= r + 1e-10, axis=1) for r in (0.005, 0.015)]


def neighbors(c, station, link, paths_a, paths_b, peaks):
    """The first score in each array is the original link, last two are one-period slips."""
    hb, ha, target = link
    rows = {}
    matches = []
    for label, source, dest, primary, linked, routes in (
        ("a", c.a, ha, c.a.marks, ha.marks, paths_a),
        ("b", c.b, hb, c.b.marks + (c.target,), hb.marks + (target,), paths_b),
    ):
        ext = outside(source, primary, c.rec.marks)
        rows[label + "_pre"] = int(sum(ext < primary[0].time))
        rows[label + "_post"] = int(sum(ext > primary[-1].time))
        all_routes = [[m.time for m in linked], *routes]
        cone = [
            m.time
            for m in station.marks
            if m.corroboration is not None and dist(m.feature, dest.end.feature) <= 0.105
        ]
        stats = {}
        for basis, times in (("free", peaks), ("cone", cone)):
            for tol, counts in zip((5, 15), support(ext, primary, all_routes, times, source.period)):
                k = f"{basis}{tol}"
                stats[k] = counts
                for ix, suffix in [(0, "observed"), (-2, "early"), (-1, "late")]:
                    rows[f"{k}_{label}_{suffix}"] = int(counts[ix])
        matches.append(stats)
    # Each alternative must respect the original non-reuse constraint inside the packet.
    # Outside it, count any compatible peak, generously allowing rivals to share evidence.
    pairs = [
        (i + 1, j + 1, b[-1] >= a[-1])
        for i, a in enumerate(paths_a)
        for j, b in enumerate(paths_b)
        if set(a).isdisjoint(b)
    ]
    for k, left in matches[0].items():
        right = matches[1][k]
        rows[k + "_joint"] = int(left[0] + right[0])
        rows[k + "_best"] = max((int(left[i] + right[j]) for i, j, _ in pairs), default="")
        rows[k + "_rival"] = max((int(left[i] + right[j]) for i, j, alt in pairs if alt), default="")
    return rows
