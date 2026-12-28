"""Cross-check a regular-train delay on unused coda arrivals. No Focal flags."""

import numpy as np
from scipy.spatial import cKDTree

from records import EPS, continuous


def matches(a, b):
    # Centre on mark 1 to retrieve a superset, then test the full delay range.
    index = cKDTree(b[:, 1:] - b[:, :1])
    neighbors = index.query_ball_point(a[:, 1:] - a[:, :1], 0.004 + EPS, p=np.inf)
    i = np.repeat(np.arange(len(a)), [len(x) for x in neighbors])
    j = np.array([v for x in neighbors for v in x], dtype=int)
    keep = np.ptp(a[i] - b[j], axis=1) <= 0.004 + EPS
    i, j = i[keep], j[keep]
    unique = (np.bincount(i)[i] == 1) & (np.bincount(j)[j] == 1)
    return i[unique], j[unique]


def anchors(a, b, decoy=False):
    patterns = b[:, :1] + b[:, -1:] - b[:, ::-1] if decoy else b
    i, j = matches(a, patterns)
    # A and B windows are returned in order, and neither can skip a mark.
    used = np.zeros(len(b), bool)
    last = -np.inf
    xy = []
    for u, v in zip(i, j):
        if a[u, 0] <= last or used[v]:
            continue
        last = a[u, -1]
        l, r = np.searchsorted(b[:, -1], b[v, 0]), np.searchsorted(b[:, 0], b[v, -1], side="right")
        used[l:r] = True
        xy.append((np.median(a[u]), np.median(a[u] - patterns[v])))
    return len(i), np.array(xy).reshape(-1, 2)


def winning(xy):
    if not len(xy):
        return np.empty((0, 2))
    d = xy[:, 1]
    starts = np.unique(d)
    s = np.sort(d)
    counts = np.searchsorted(s, starts + 1 + EPS, side="right") - np.searchsorted(s, starts)
    lo = starts[np.argmax(counts)]
    return xy[(d >= lo) & (d <= lo + 1 + EPS)]


def cluster(xy):
    sel = winning(xy)
    if not len(sel):
        return 0, sel
    bins = sel[:, 0] // 300
    med = np.array([np.median(sel[bins == k], axis=0) for k in np.unique(bins)])
    return len(sel), med


def errors(label, e):
    if len(e):
        z = abs(e)
        print(
            f"  {label} n={len(e)} median/max_s={np.median(z):.6f}/{z.max():.6f}",
            "within_50/100/200ms",
            *(sum(z <= q + EPS) for q in (0.05, 0.1, 0.2)),
        )
    else:
        print(f"  {label} n=0")


def clock_test(data, windows):
    print("\nCLOCKS. Before any credit screen. A minus B in elapsed seconds.")
    for tags, events in sorted(data.items()):
        a, b = (continuous(k, windows[k]) for k in tags)
        count, points = anchors(a, b)
        decoy = matches(a, b[:, :1] + b[:, -1:] - b[:, ::-1])
        size, bins = cluster(points)
        truth = np.array(
            [
                [np.median(x), np.median(x - y)]
                for x, y in (
                    [continuous(k, t) for k, t in zip(tags, event.times)] for event in events
                )
            ]
        )
        tt, dd = truth.T
        print(
            *tags,
            "windows",
            len(a),
            len(b),
            "unique/reversed",
            count,
            len(decoy[0]),
            "disjoint/cluster/bins",
            len(points),
            size,
            len(bins),
            "codas/clicks",
            len(truth),
            sum(len(q.times[0]) for q in events),
            f"observed_s={dd.min():.6f}..{dd.max():.6f}",
        )
        if len(bins) < 2:
            print("  no fit")
            continue
        (t0, y0), (t1, y1) = bins[0], bins[-1]
        offset = np.median(bins[:, 1])
        rate = (y1 - y0) / (t1 - t0)
        inside = (t0 - EPS <= tt) & (tt <= t1 + EPS)
        print(
            f"  support_s={t0:.3f}..{t1:.3f} constant_s={offset:.6f}",
            f"first_s={y0:.6f} slope_ppm={1e6 * rate:.3f}",
        )
        errors("constant.all", dd - offset)
        errors("constant.inside", dd[inside] - offset)
        if abs(rate) > 50e-6:
            print("  slope outside 50 ppm")
            continue
        delta = dd - (y0 + rate * (tt - t0))
        errors("line.all", delta)
        errors("line.inside", delta[inside])
        i = abs(delta).argmax()
        print(
            "  largest absolute line error, S19A rows",
            *events[i].lines,
            f"signed_s={delta[i]:.6f} bracketed={int(inside[i])}",
        )
