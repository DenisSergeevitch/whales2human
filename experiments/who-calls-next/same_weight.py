#!/usr/bin/env python3
"""Does the answer hang on how the pairs are weighed? Every collection of the page counted in three ways. Written on 26 December 2026, after the count. No vote.

    python3 same_weight.py dswp-2014-2016-retagged-maor-2025.csv > same_weight.txt        in the folder that work.py fills. The table is S19A of SOURCES.md, for the rows of Dominica

test    an encounter with a short and b long pairs weighs ab / (a + b), at most 5, as in plan.md
alike   every encounter with both kinds of pairs weighs the same
pairs   every pair weighs the same, whatever its encounter
In brackets 95% limits: whole encounters (off Dominica whole tags or whole days) drawn by lot 10,000 times. They can lie a point beside those of the other outputs, because other lots are drawn.
"""
import sys
import numpy as np
from collections import defaultdict
import direction as d, dominica, known, voice
import next as nx

WAYS, MOST, DRAWS, DAY = ("test", "alike", "pairs"), 5., 10000, "1706-58"       # the last one is the encounter of 19 July 2017 off Hawaii, three groups far from each other (T-1090)


def weight(way, N):
    """What one pair weighs, by encounter (rows) and kind (short, long and, by voice, minutes apart)."""
    if way == "pairs": return np.ones(N.shape)
    a, b = N[:, 0], N[:, 1]; w = np.where((a > 0) & (b > 0), np.minimum(MOST, a * b / np.maximum(a + b, 1)) if way == "test" else 1., 0.); return np.where(N > 0, w[:, None] / np.maximum(N, 1), 0.)


def draws(n): return np.vstack([np.arange(n), np.random.default_rng(0).integers(0, n, (DRAWS, n))])      # row 0 is the count itself
def limits(v): return 100 * np.nanpercentile(v[1:], (2.5, 97.5))
def share(v): return "{:.0f}% ({:.0f} to {:.0f})".format(100 * v[0], *limits(v))
def points(v): return "{:+.0f} ({:+.0f} to {:+.0f})".format(100 * v[0], *limits(v)).replace("-0 ", "0 ").replace("-0)", "0)").replace("+0 ", "0 ").replace("+0)", "0)")


def told(name, N, S, unit="encounters"):
    """Callers that are known: N pairs and S of them from the same whale, by encounter, short and long."""
    D = draws(len(N)); return say(name, N, {way: (lambda w: (w * S)[D].sum(1) / np.maximum((w * N)[D].sum(1), 1e-9))(weight(way, N)) for way in WAYS}, unit)


def heard(name, N, L, T, K):
    """Callers by voice, as next.py counts: L likeness, T what two halves of the calls have, K what one whale keeps over the pause."""
    D = draws(len(N)); X = {}
    for way in WAYS: w = weight(way, N); f = lambda x: (w * x)[D].sum(1); r = f(L) / np.maximum(f(T), 1e-9); own = f(K)[:, :2] / np.maximum(f(N)[:, :2], 1e-9); X[way] = (r[:, :2] - r[:, 2:]) / np.maximum(own - r[:, 2:], .05)
    return say(name, N, X)


def say(name, N, X, unit="encounters"):
    both = ((N[:, 0] > 0) & (N[:, 1] > 0)).sum(); print(f"\n{name}: {N[:, 0].sum():.0f} short and {N[:, 1].sum():.0f} long pairs, {both} {unit} have both")
    for way, x in X.items(): print(f"   {way:5}  the same whale next in {share(x[:, 0])} after short pauses and in {share(x[:, 1])} after long ones, step {points(x[:, 1] - x[:, 0])}")
    return {way: x[:, 1] - x[:, 0] for way, x in X.items()}


def recorders(calls, voices, alone, looks=None):
    """The pairs of next.py, summed by encounter."""
    W = nx.tables(looks) if looks else []; C = nx.Calls(calls, voices, None, nx.no_vote(W)); keep = np.ravel(nx.Alone(alone, nx.voters(W) if W else None).keeps()); edge = [c[1] for c in nx.CLASSES]
    kinds = [C.next & C.near(nx.SHORT), C.next & C.near(nx.LONG), C.near(nx.LATER)]; k = keep[np.minimum(np.searchsorted(edge, C.quiet, "right"), len(keep) - 1)]; return [np.stack([np.bincount(C.of[q], v[q], C.n) for q in kinds], 1) for v in (np.ones(len(C.of)), C.like, C.top, k)]


def towed(ok, R, E, voices, alone, looks):
    """The very same pairs off Hawaii by direction and by voice, as known.py takes them, summed by encounter: names of the encounters, and pairs, from one direction, L, T, K."""
    group = {r["encounter"]: r["field_encounter"] for r in E}; V = {(r["encounter"], r["start"]): r for r in nx.tables(voices)}; at = {k: i for i, k in enumerate(V)}; O, Q = (voice.read([r[k] for r in V.values()]) for k in ("odd", "even")); half = np.maximum((O * Q).sum(1), 0); W = nx.tables(looks); keep = np.ravel(nx.Alone(alone, nx.voters(W)).keeps()); edge = [c[1] for c in nx.CLASSES]; by, P = defaultdict(list), defaultdict(lambda: np.zeros((5, 3)))
    for r in R:
        if ok(r): by[r["encounter"]].append(r)
    for e, v in by.items():
        v.sort(key=lambda r: float(r["start"])); u = [at.get((e, r["start"])) for r in v]; a, b, m = (np.array([float(r[k]) for r in v]) for k in ("start", "end", "delay_ms"))
        for i in range(len(v)):
            for j in range(i + 1, len(v)):
                q, off = a[j] - b[i], abs(m[i] - m[j]); kind = 0 if j == i + 1 and d.SHORT[0] <= q < d.SHORT[1] else 1 if j == i + 1 and d.LONG[0] <= q < d.LONG[1] else 2 if d.LATER[0] <= q < d.LATER[1] else None
                if kind is None or u[i] is None or u[j] is None or d.SAME < off < known.OTHER: continue
                P[group[e]][:, kind] += 1, off <= d.SAME, voice.alike(O, Q, np.array([u[i]]), np.array([u[j]]))[0], np.sqrt(half[u[i]] * half[u[j]]), keep[min(np.searchsorted(edge, q, "right"), len(keep) - 1)]
    return np.array(sorted(P)), np.moveaxis(np.array([P[e] for e in sorted(P)]), 1, 0)


def main(path):
    print("\n".join(__doc__.strip().splitlines()[4:])); tag, q, s = dominica.pairs(dominica.load(path), 1, np.random.default_rng(0)); day = np.array([t[:5] for t in tag])
    for name, key in (("tags", tag), ("days", day)): cell = lambda v: np.array([[v[(key == t) & (q >= a) & (q < b)].sum() for a, b in (dominica.SHORT, dominica.LONG)] for t in sorted(set(key))], float); told(f"Dominica, by the labels, whole {name}", cell(np.ones(len(s))), cell(s), name)
    looks = "looks.csv,samoa-looks.csv"; test = heard("Recorders of the Pacific, by voice, the test", *recorders("calls.csv", "voices.csv,voices-samoa.csv", "alone.csv", looks)); heard("Gulf of Mexico, by voice", *recorders("gulf.csv", "gulf-voices-1.csv,gulf-voices-2.csv", "gulf-alone.csv"))
    R, E = d.tables(); likely, clear = d.rules(R)
    for name, ok in (("likely calls", likely), ("clear calls", clear)):
        P, _ = d.pairs(R, E, ok); g = np.array(sorted({e for e, *_ in P})); cell = lambda f: np.array([[sum(f(x) for e, p, x in P if e == h and a <= p < b) for a, b in (d.SHORT, d.LONG)] for h in g], float); A, B = cell(lambda x: 1), cell(float); G, X = towed(ok, R, E, "known-voices.csv", "alone.csv", looks)
        for more, k, m in (("", g == g, G == G), (", without 19 July 2017", g != DAY, G != DAY)):
            step = told(f"Off Hawaii, by direction, {name}, all pairs{more}", A[k], B[k]); N, S, L, T, K = X[:, m]; told(f"Off Hawaii, by direction, {name}, the pairs of the check{more}", N[:, :2], S[:, :2]); heard(f"Off Hawaii, by voice, {name}, the pairs of the check{more}", N, L, T, K); far = far if more else step
        print(f"\nHow much larger the step off Hawaii is than at the recorders of the Pacific: by direction there, {name}, all pairs, by voice here"); [print(f"   {way:5}  {points(far[way] - test[way])} points") for way in WAYS]


if __name__ == "__main__": main(sys.argv[1])
