"""Trying to break the second step of plan.md, written after its scores.

    python3 breaks.py > breaks.txt

Harder rules for "different", the same hour of other days, whales that most likely came back, and the earlier whale as a forecast."""
import csv

import numpy as np

import sizes as Z
from both_ends import ENDS, SEASONS, SURE

TAB = "ranged.csv"


def line(name, W, z, i, j, rng):
    if len(set(W.date[j])) < 6:
        print(f"  {name}: {len(i)} pairs, too few dates")
    else:
        print(f"  {name}: {Z.text(Z.likeness(W, z, i, j, rng))}")


def forecast(W, z, i, j, rng):
    """squared error of the later whale taken off by the middle of the earlier ones of other size, slope from the other runs of dates"""
    u, k = np.unique(j, return_inverse=True)
    n = np.bincount(k)
    if W.what == "sideways":                                                 # the common velocity that fits the earlier speeds best, shrunk, seen from the later bearing
        x = np.zeros(len(u))
        for q in range(len(u)):
            a = W.a[i[k == q]]
            H = np.column_stack([np.cos(a), np.sin(a)])
            v = np.linalg.solve(H.T @ H + np.eye(2), H.T @ z[i[k == q]])
            x[q] = np.cos(W.a[u[q]]) * v[0] + np.sin(W.a[u[q]]) * v[1]
    else:
        x = np.bincount(k, z[i]) / (n + 1)
    y = z[u]
    day = (W.start[u] // 86400).astype(int)
    d = np.unique(day)
    run = np.cumsum(np.r_[0, np.diff(d) > 1])[np.searchsorted(d, day)]
    p = np.zeros(len(u))
    for r in np.unique(run):
        o = run != r
        p[~o] = x[~o] * (x[o] @ y[o]) / (x[o] @ x[o])
    a, b = np.bincount(run, (y - p) ** 2), np.bincount(run, y ** 2)
    q = rng.integers(len(a), size=(4000, len(a)))
    lo, hi = np.percentile(1 - a[q].sum(1) / b[q].sum(1), [2.5, 97.5])
    h = b.argmax()
    print(f"  as a forecast it takes {1 - a.sum() / b.sum():.1%} ({lo:.1%} to {hi:.1%}) off the squared error of {len(u)} later whales in {len(a)} runs of dates, without the heaviest run {1 - np.delete(a, h).sum() / np.delete(b, h).sum():.1%}")


for what in ("depth", "sideways", "pace"):
    W, rng = Z.Whales(what, TAB), np.random.default_rng(5)
    z = W.plain()
    r = [q for q in csv.DictReader(open(TAB)) if q[what] and q["clear"] == "1"]
    e, l = (np.array([float(q[k]) if q["early_clear"] == q["late_clear"] == "1" else np.nan for q in r]) for k in ("early", "late"))
    steady = abs(e - l) < Z.SAME
    print(f"{what}: {steady.sum()} of {len(steady)} whales with one size in both halves of the track")
    i, j = W.pairs(1, 45)
    gap = abs(W.size[i] - W.size[j])
    line("more than 0.3 ms apart, as planned", W, z, i, j, rng)
    for g in (.5, .8, 1.2):
        line(f"more than {g} ms apart", W, z, i[gap > g], j[gap > g], rng)
    ratio = np.maximum(W.size[i], W.size[j]) / np.minimum(W.size[i], W.size[j])
    m = (abs(ratio - 2) > .15) & (abs(ratio - 1.5) > .1)
    line("without sizes near 2 to 1 or 3 to 2, as a wrong peak would give", W, z, i[m], j[m], rng)
    m = steady[i] & steady[j]
    line("both sizes the same in both halves of the track", W, z, i[m], j[m], rng)
    m = steady[i] | steady[j]
    line("at least one of them", W, z, i[m], j[m], rng)
    a, b = W.pairs(1, 45, "same")
    far = abs(np.degrees(np.angle(np.exp(1j * (W.a[a] - W.a[b])))))
    line("one size and within 20 degrees, most likely one whale", W, z, a[far < 20], b[far < 20], rng)
    line("one size and more than 60 degrees apart, rather two", W, z, a[far > 60], b[far > 60], rng)
    a, b = W.pairs(2 * 1440, 15 * 1440)
    clock = abs(((W.start[b] - W.end[a]) / 60 + 720) % 1440 - 720)
    line("different size, 2 to 15 days apart, same time of day within 45 min", W, z, a[clock < 45], b[clock < 45], rng)
    for lo, hi in ((90, 180), (180, 360), (360, 720)):
        line(f"different size, {lo // 60 if lo > 90 else 1.5} to {hi // 60} h", W, z, *W.pairs(lo, hi), rng)
    t0 = W.start - np.array([float(q["start"]) for q in r])                  # surely two by both rules of ../two-ends as well, from the end of the one track to the start of the other
    g = {k: np.array([float(ENDS[int(q["row"])][k]) for q in r]) for k in ("x0", "y0", "till0", "x1", "y1", "from1", "range")}
    most = 2.504 * (t0[j] + g["till0"][j] - t0[i] - g["from1"][i] + 1)
    r1, r0 = np.hypot(g["x1"], g["y1"])[i], np.hypot(g["x0"], g["y0"])[j]
    apart = abs(np.angle(np.exp(1j * (np.arctan2(g["y1"], g["x1"])[i] - np.arctan2(g["y0"], g["x0"])[j]))))
    m = .7 * np.minimum(r1, r0) * np.sin(np.minimum(apart, np.pi / 2)) > most + 100
    line("different size and surely two by the bearing", W, z, i[m], j[m], rng)
    test = np.array([ENDS[int(q["row"])]["deployment"] in SEASONS["test"] for q in r])
    band = np.digitize(np.maximum(g["range"][i], g["range"][j]), [2000, 2500, 3000, 3500])
    m = np.hypot(g["x1"][i] - g["x0"][j], g["y1"][i] - g["y0"][j]) > most + np.where(test[i], SURE["test"][band], SURE["development"][band])
    line("different size and surely two by the ends of the tracks", W, z, i[m], j[m], rng)
    forecast(W, z, i, j, rng)
