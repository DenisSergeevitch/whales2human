#!/usr/bin/env python3
"""Second count of all four jobs, written apart from who.py and judge.py: other formulas, other ways to an interval.

    python3 recount.py pacific_calls.csv whales.csv minutes.csv.gz ../seabed-copy/moorings.csv

Calls: lags in whole tenths of a millisecond, a window of 1.5 ms laid over all differences, no pairing of clicks.
Length: counted by hand, interval by leaving out one day at a time.
Distance and depth: no formula. The whale is moved through the water until its echoes come at the right moment, with the exact ways (microphone 10 m above a flat ground, 1,500 m/s).
"""
import csv, gzip, math, random, sys
from collections import Counter, defaultdict
from scipy.optimize import brentq
from scipy.stats import spearmanr

HIGH, C = 10., 1.5                                             # m above the ground; m per ms


def calls(path):
    by = defaultdict(list)
    for r in csv.DictReader(open(path)):
        t = float(r["start"]); c = [t]
        for g in r["gaps"].split(): t += float(g) / 1e3; c.append(t)
        by[r["deployment"], r["file"]].append(c)
    over = twice = 0; where = Counter()
    for k, L in by.items():
        L.sort()
        for i, a in enumerate(L):
            for b in L[i + 1:]:
                if b[0] - a[0] >= .5: break
                if b[0] > a[-1]: continue
                d = sorted(round(1e4 * (y - x)) for x in a for y in b); need = max(4, min(len(a), len(b)) - 1); hit = max(sum(v <= w <= v + 15 for w in d) for v in d); over += 1
                if hit >= need: twice += 1; where[k[0]] += 1
    return over, twice, where


def leave_one_out(pairs):
    """Mean of all values, and its 95% limits from the means without one day each (day, value)."""
    by = defaultdict(list)
    for d, v in pairs: by[d].append(v)
    n = sum(map(len, by.values())); s = sum(map(sum, by.values())); m = s / n; L = [(s - sum(v)) / (n - len(v)) for v in by.values()]; k = len(L); a = sum(L) / k; e = math.sqrt((k - 1) / k * sum((x - a) ** 2 for x in L)); return m, m - 1.96 * e, m + 1.96 * e


def ways(h, z, u): return math.hypot(h, u - z), math.hypot(h, u + z), math.hypot(h, u + 2 * HIGH - z)


def far(ms, z, u):
    """Horizontal distance at which a whale z m deep has its surface echo ms after the click; 0 if it can never be so late."""
    f = lambda h: ways(h, z, u)[1] - ways(h, z, u)[0] - C * ms; return 0. if f(0.) <= 0 else brentq(f, 0., 2e5)


def place(ms, copy, u):
    """Depth and distance at which both echoes come right. Without a solution the nearest end of the water."""
    top = C * ms / 2 + .01; g = lambda z: (lambda w: w[2] - w[0])(ways(far(ms, z, u), z, u)) - C * copy
    if top >= u: return u, 0.
    a, b = g(top), g(u - .01); z = top if a <= 0 else u if b >= 0 else brentq(g, top, u - .01); return z, ways(far(ms, min(z, u - .01), u), min(z, u - .01), u)[0]


def partial(a, b, others):
    """Rank correlation of a and b with the others held fixed, one after the other."""
    if not others: return spearmanr(a, b)[0]
    *rest, c = others; ab, ac, bc = partial(a, b, rest), partial(a, c, rest), partial(b, c, rest); return (ab - ac * bc) / math.sqrt((1 - ac * ac) * (1 - bc * bc))


def main(pacific, whales, minutes, moorings):
    n, k, w = calls(pacific); print(f"CALLS: {n} pairs overlap, {k} are one call heard twice; by recorder {dict(w)}")
    W = list(csv.DictReader(open(whales))); day = [(r["deployment"], r["file"][:8]) for r in W]; ok = {v: [abs(float(r[v + '1'].split()[0]) - float(r[v + '2'].split()[0])) <= .15 for r in W] for v in ("raw", "right", "sand", "rock")}; sham = [float(r["sham"]) for r in W]
    print(f"LENGTH: {len(W)} whales read twice. Echo left in {sum(ok['raw'])} agree, taken out {sum(ok['right'])}; agree only without the echo {sum(b and not a for a, b in zip(ok['raw'], ok['right']))}, only with it {sum(a and not b for a, b in zip(ok['raw'], ok['right']))}")
    say = lambda x: f"{100 * x[0]:+.1f} ({100 * x[1]:+.1f} to {100 * x[2]:+.1f})"
    print("   right less left in ", say(leave_one_out([(d, b - a) for d, a, b in zip(day, ok["raw"], ok["right"])]))); print("   right less sham    ", say(leave_one_out([(d, b - s) for d, s, b in zip(day, sham, ok["right"])]))); print("   right less wrong   ", say(leave_one_out([(d, b - (s + r) / 2) for d, s, r, b in zip(day, ok["sand"], ok["rock"], ok["right"])])))
    H = {r["deployment"]: float(r["depth_m"]) for r in csv.DictReader(open(moorings))} | {"dep02_s7": 440., "dep04_s7": 440.}; M = defaultdict(list)
    for r in csv.DictReader(gzip.open(minutes, "rt") if minutes.endswith(".gz") else open(minutes)):
        if r["bands"]: M[r["deployment"], r["file"], r["whale"]].append(r)
    X = []
    for (d, f, _), q in M.items():
        if len(q) < 3: continue
        u = H[d] - HIGH; z = min(430., .8 * u); B = [[float(v) for v in r["bands"].split()] for r in q]; tone = sum(b[4] - b[2] for b in B) / len(B); km = sum(max(ways(far(float(r["surface"]), z, u), z, u)[0], u - z) for r in q) / len(q) / 1e3; deep = None
        if q[0]["way_right"] != "": p = sorted(place(float(r["surface"]), float(r["way_right"]), u)[0] for r in q); deep = (p[(len(p) - 1) // 2] + p[len(p) // 2]) / 2
        X.append((d, km, tone, deep, H[d]))
    print(f"DISTANCE: {len(X)} whales, rank {spearmanr([x[1] for x in X], [x[2] for x in X])[0]:+.2f}")
    Y = sorted((x for x in X if x[3] is not None), key=lambda x: x[1]); med = lambda v: (lambda s: (s[(len(s) - 1) // 2] + s[len(s) // 2]) / 2)(sorted(v)); off = [y[2] - med([v[2] for v in Y[max(0, i - 20):i + 21]]) for i, y in enumerate(Y)]; own = partial([y[3] for y in Y], off, [[y[1] for y in Y], [y[4] for y in Y]])
    print(f"DEPTH: {len(Y)} whales, {med([y[3] for y in Y]):.0f} m in the middle; depth against the tones beyond the distance {own:+.2f}")
    g = random.Random(1); at = defaultdict(list); [at[y[0]].append(i) for i, y in enumerate(Y)]; low = 0
    for _ in range(1000):
        z = [0.] * len(Y)
        for L in at.values():
            for i, j in zip(L, g.sample(L, len(L))): z[i] = Y[j][3]
        low += partial(z, off, [[y[1] for y in Y], [y[4] for y in Y]]) <= own
    print(f"   depths dealt out anew among the whales of a recorder: {low} of 1000 as low")


if __name__ == "__main__": main(*sys.argv[1:])
