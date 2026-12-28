"""Do companions change their movement in the same hour in a second sea? again.py FILE.csv [--plan]

The measure of experiments/shared-turn, in one file, with nothing fitted here: the two weights of a whale's own past come from
the Gulf of California. FILE.csv is the FastLoc GPS table of doi:10.5441/001/1.44cb3946 (CC0). With --plan it is instead
gps.csv of doi:10.5441/001/1.rj857167, the tracks on which the measure was made, to see how much data the test needs."""
import csv
import datetime
import hashlib
import itertools
import sys
from collections import defaultdict

import numpy as np

MD5 = {"56b58e12f0a89c04173c15ad84390cd0": "mexico"}                             # as listed by the archive, before the download
OLD = "93ee6299297c776ac23ef01387987d533bf3ec8a4d11cb5d6f213a1d0dd57599"
WEIGHTS = (0.9397, -0.2536)                                                     # from the Gulf of California, frozen
RINGS = [(0, 1), (1, 2), (2, 5), (5, 10), (10, 20), (20, 80), (80, 300)]
NEED_HOURS, NEED_PAIRS = 30, 3


def sec(s):
    return datetime.datetime.fromisoformat(s[:19]).replace(tzinfo=datetime.timezone.utc).timestamp()


def load(path, sats=5, fastest=15.0):
    """whale -> array of (hours UTC, east km, north km); drops marked and impossible fixes"""
    out, rows = defaultdict(list), []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if (r.get("manually-marked-outlier") or "").lower() == "true" or not r["location-lat"] or float(r.get("gps:satellite-count") or 0) < sats:
                continue
            rows.append((r["individual-local-identifier"], sec(r["timestamp"]) / 3600, float(r["location-lat"]), float(r["location-long"])))
    la0, lo0 = np.median([r[2] for r in rows]), np.median([r[3] for r in rows])
    for k, t, la, lo in rows:
        out[k].append((t, (lo - lo0) * 111.195 * np.cos(np.radians(la0)), (la - la0) * 111.195))
    for k, v in out.items():
        v = np.array(sorted(v))
        v = v[np.r_[True, np.diff(v[:, 0]) > 0]]
        while len(v) > 2:
            d = np.hypot(np.diff(v[:, 1]), np.diff(v[:, 2])) / np.maximum(np.diff(v[:, 0]), .1)
            bad = np.flatnonzero((np.r_[0, d] > fastest) & (np.r_[d, 0] > fastest))
            if not len(bad):
                break
            v = np.delete(v, bad[0], 0)
        out[k] = v
    return dict(out)


def grid(T, gap=1.5):
    """whale -> {hour: position}, straight between fixes at most `gap` hours apart"""
    out = {}
    for k, v in T.items():
        h, out[k] = v[:, 0], {}
        for q in range(int(np.ceil(h[0])), int(h[-1]) + 1):
            j = max(1, np.searchsorted(h, q))
            if j < len(h) and h[j] - h[j - 1] <= gap:
                out[k][q] = v[j - 1, 1:] + (q - h[j - 1]) / (h[j] - h[j - 1]) * (v[j, 1:] - v[j - 1, 1:])
    return out


def parts(P):
    return [(k, q, p[q + 1] - p[q], p[q] - p[q - 1], (p[q] - p[q - 3]) / 3) for k, p in P.items() for q in p if q + 1 in p and q - 1 in p and q - 3 in p]


def news(P, w):
    out = {k: {} for k in P}
    for k, q, y, a, b in parts(P):
        out[k][q] = y - w[0] * a - w[1] * b
    return out


def pairs(P, N, lag=0):
    """distance, news of a, news of b (lag hours later), six-hour block, name"""
    R = [(np.hypot(*(P[a][q] - P[b][q])), N[a][q], N[b][q + lag], q // 6, a + "-" + b) for a, b in itertools.combinations(sorted(P), 2) for q in N[a] if q + lag in N[b] and q in P[b]]
    return [np.array(x) for x in zip(*R)] if R else [np.zeros(0), np.zeros((0, 2)), np.zeros((0, 2)), np.zeros(0), np.zeros(0)]


def test(A, B, g, rng, n=9999):
    """agreement of the news as a correlation of vectors; chance: one random angle for each six hours"""
    _, k = np.unique(g, return_inverse=True)
    d, c = np.bincount(k, (A * B).sum(1)), np.bincount(k, A[:, 0] * B[:, 1] - A[:, 1] * B[:, 0])
    z = np.sqrt((A * A).sum() * (B * B).sum())
    t = rng.uniform(0, 2 * np.pi, (n, len(d)))
    null = (np.cos(t) @ d + np.sin(t) @ c) / z
    return d.sum() / z, (1 + (null >= d.sum() / z).sum()) / (n + 1), np.percentile(null, 95)


def line(name, X, k, rng):
    if k.sum() < 10:
        print(f"  {name}: {k.sum()} pair-hours, too few")
        return
    r, p, hi = test(X[1][k], X[2][k], X[3][k], rng)
    print(f"  {name}: {r:+.3f}, chance to {hi:+.3f}, p {p:.4f}; {k.sum()} pair-hours, {len(np.unique(X[4][k]))} pairs, {len(np.unique(X[3][k]))} blocks")


def main():
    path, rng = sys.argv[1], np.random.default_rng(20261229)
    with open(path, "rb") as f:
        raw = f.read()
    if "--plan" in sys.argv:
        assert hashlib.sha256(raw).hexdigest() == OLD
        P = grid(load(path))
        R = parts(P)
        w = np.linalg.lstsq(np.c_[np.ravel([r[3] for r in R]), np.ravel([r[4] for r in R])], np.ravel([r[2] for r in R]), rcond=None)[0]
        print("Gulf of California: weights", w.round(4), "frozen", WEIGHTS)
        X = pairs(P, news(P, WEIGHTS))
        near = X[0] < 5
        line("within 5 km, frozen weights", X, near, rng)
        A, B, g = (x[near] for x in X[1:4])
        blocks = np.unique(g)
        for want in (15, 30, 60, 120):                                             # whole blocks drawn until so many pair-hours are reached
            hit = {0: [], 1: []}
            for _ in range(400):
                k = np.zeros(len(g), bool)
                for b in rng.permutation(blocks):
                    k |= g == b
                    if k.sum() >= want:
                        break
                a, c, gg = A[k], B[k], g[k]
                hit[1].append(test(a, c, gg, rng, 399)[1] <= .05)
                turn = {b: rng.uniform(0, 2 * np.pi) for b in np.unique(gg)}      # no link: the companion turned at random for each block
                t = np.array([turn[b] for b in gg])
                c = np.c_[np.cos(t) * c[:, 0] - np.sin(t) * c[:, 1], np.sin(t) * c[:, 0] + np.cos(t) * c[:, 1]]
                hit[0].append(test(a, c, gg, rng, 399)[1] <= .05)
            print(f"  {want} pair-hours: found in {np.mean(hit[1]):.0%} of 400 draws, false alarm in {np.mean(hit[0]):.0%}")
        return
    assert MD5.get(hashlib.md5(raw).hexdigest()) == "mexico", "another file"
    T = load(path)
    P = grid(T)
    N = news(P, WEIGHTS)
    X = pairs(P, N)
    near = X[0] < 5
    hours, who = int(near.sum()), len(np.unique(X[4][near]))
    print(f"{len(T)} whales, {sum(len(v) for v in T.values())} fixes, {hours} pair-hours within 5 km, {who} pairs")
    if hours >= 10:
        r, p, hi = test(X[1][near], X[2][near], X[3][near], rng)
        verdict = "too few to tell" if hours < NEED_HOURS or who < NEED_PAIRS else "repeated" if p <= .05 else "not repeated"
        print(f"  within 5 km: agreement {r:+.3f}, chance to {hi:+.3f}, p {p:.4f} -> {verdict}")
    else:
        print("  -> too few to tell")
    print("by distance")
    for a, b in RINGS:
        line(f"{a} to {b} km", X, (X[0] >= a) & (X[0] < b), rng)
    print("by pair, within 5 km")
    for k in np.unique(X[4][near]):
        line(str(k), X, near & (X[4] == k), rng)
    print("one whale's news against the other's later, within 5 km, both orders")
    for lag in (1, 2, 3, 24, 48, 72):
        Y = [np.concatenate(v) for v in zip(pairs(P, N, lag), pairs(P, N, -lag))]
        line(f"{lag} h", Y, Y[0] < 5, rng)
    print("other choices, within 5 km")
    for name, t, gap in (("four satellites", load(path, 4), 1.5), ("six satellites", load(path, 6), 1.5), ("gaps up to 1 h", T, 1.0), ("gaps up to 3 h", T, 3.0)):
        Q = grid(t, gap)
        Y = pairs(Q, news(Q, WEIGHTS))
        line(name, Y, Y[0] < 5, rng)


if __name__ == "__main__":
    main()
