#!/usr/bin/env python3
"""Looked at after the count, for the page and its details. Nothing here has a vote.

    python3 more.py counted.csv courses.csv hours.csv [second_hours.csv] > more.txt

1. Every place and hydrophone, with the range of the middle if the recordings are drawn again
2. The scatter in four parts (power.py): places, hydrophones of one place, recordings, whales of one recording
3. How much one recording says, and how many a place needs
4. The course of the echo in time: do two recordings look more alike if they share the place, or the hydrophone?
5. Days between recordings
6. How loud must a recording be to hold a whale that counts?
7. Every recording far from the middle of its place
"""
import csv, sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
import numpy as np
import islands
from power import parts
from rules import chance, column, enough, rest
from verdict import NUMBERS, load

FAR = {"all_db": 8., "stretch": .33}; T = np.arange(.3, 2.21, .05); rng = np.random.default_rng(5)
when = lambda rec: datetime.strptime("_".join(rec.split("_")[-2:]), "%Y%m%d_%H%M%S").replace(tzinfo=timezone.utc).timestamp() / 86400
norm = lambda y: (y - y.mean(-1, keepdims=True)) / np.maximum(np.sqrt(((y - y.mean(-1, keepdims=True)) ** 2).sum(-1, keepdims=True)), 1e-12)


def recordings(R, k):
    """place, hydrophone, recording: the middle of its whales, the angle taken out, on the scale of the number itself."""
    y = rest(R, column(R, k)) + np.median(column(R, k)); A = defaultdict(list); [A[r["place"], r["hydrophone"], r["recording"]].append(v) for r, v in zip(R, y)]; return {u: float(np.median(v)) for u, v in A.items()}


def span(v): v = np.array(v); b = np.median(v[rng.integers(0, len(v), (4000, len(v)))], 1); return f"{np.median(v):6.2f} ({np.quantile(b, .025):.2f} to {np.quantile(b, .975):.2f})"


def courses(R, f):
    """Mean course of the echo of every recording, .3 to 2.2 ms after the first return, each whale with mean 0 and size 1."""
    W = {(r["recording"], int(r["whale"])): r for r in R}; A = defaultdict(list); G = csv.reader(open(f)); x = np.array([float(v) for v in next(G)[2:]])
    for r in G:
        if w := W.get((r[0], int(r[1]))): A[w["place"], w["hydrophone"], w["recording"]].append(norm(np.interp(T, x, np.convolve([float(v) for v in r[2:]], np.ones(3) / 3, "same"))))
    return list(A), np.array([norm(np.mean(v, 0)) for v in A.values()])


if __name__ == "__main__":
    R = load(sys.argv[1]); M = {k: recordings(R, k) for k, _ in NUMBERS}; U = list(M["all_db"])
    print("1. EVERY PLACE, the angle taken out; in brackets the range of the middle if the recordings are drawn again"); P = sorted({u[0] for u in U}, key=lambda p: (-np.median([v for u, v in M["all_db"].items() if u[0] == p]), p))
    for p in P:
        S = [u for u in U if u[0] == p]; print(f"{p:12s} {len({u[1] for u in S})} hydrophones {len(S):3d} recordings {sum(r['place'] == p for r in R):3d} whales   " + "   ".join(span([M[k][u] for u in S]) for k in M))
        for h in sorted({u[1] for u in S}): Q = [u for u in S if u[1] == h]; print(f"   {h:9s}              {len(Q):3d} recordings   " + "   ".join(span([M[k][u] for u in Q]) for k in M))
    print("\n2. THE SCATTER in four parts")
    for k, name in NUMBERS: a = parts(R, rest(R, column(R, k))); print(f"{name}: between places {a[0]:.2f}, hydrophones of one place {a[1]:.2f}, recordings {a[2]:.2f}, whales of one recording {a[3]:.2f}. Of the scatter between recordings {100 * a[0] ** 2 / (a[0] ** 2 + a[1] ** 2 + a[2] ** 2 + a[3] ** 2 / 2):.0f} of 100 parts go with the place")
    print("\n3. HOW MANY RECORDINGS for a place: 95 of 100 middles of so many recordings lie within")
    for k, name in NUMBERS:
        d = np.concatenate([[M[k][u] - np.median([M[k][v] for v in U if v[0] == p]) for u in U if u[0] == p] for p in P if sum(u[0] == p for u in U) >= 5]); print(f"{name}: " + ", ".join(f"{m} recordings {np.quantile(np.abs(np.median(rng.choice(d, (8000, m)), 1)), .95):.2f}" for m in (1, 3, 5, 10, 20)))
    print("\n4. THE COURSE OF THE ECHO, .3 to 2.2 ms after the first return: mean likeness of two recordings (1 the same, 0 nothing in common)"); V, C = courses(R, sys.argv[2]); i, j = np.triu_indices(len(V), 1); s = (C @ C.T)[i, j]; p, h = (np.array([v[q] for v in V]) for q in (0, 1)); a, b = p[i] == p[j], h[i] == h[j]
    print("   " + "; ".join(f"{name} {s[k].mean():+.3f} ({k.sum()} pairs)" for name, k in (("one hydrophone at one place", a & b), ("one place, two hydrophones", a & ~b), ("one hydrophone, two places", ~a & b), ("place and hydrophone differ", ~a & ~b)) if k.any()))
    u = sorted(set(zip(p, h))); u = [x for x in u if sum((p == x[0]) & (h == x[1])) >= 3]; E = np.array([norm(C[(p == x[0]) & (h == x[1])].mean(0)) for x in u]); i, j = np.triu_indices(len(u), 1); s = (E @ E.T)[i, j]; g = np.array([x[0] for x in u]); own = lambda g: s[g[i] == g[j]].mean() - s[g[i] != g[j]].mean(); x = own(g)
    print(f"   hydrophones with three recordings or more, middle course of each: at one place {s[g[i] == g[j]].mean():+.3f}, at two places {s[g[i] != g[j]].mean():+.3f}, chance by lot {np.mean([own(g[rng.permutation(len(g))]) >= x - 1e-12 for _ in range(4000)]):.4f}")
    print("\n5. DAYS BETWEEN two recordings of one place: middle difference")
    for k, name in NUMBERS:
        d, t = [], []
        for q in P: S = [u for u in U if u[0] == q]; [(d.append(abs(M[k][x] - M[k][y])), t.append(abs(when(x[2]) - when(y[2])))) for n, x in enumerate(S) for y in S[n + 1:]]
        d, t = np.array(d), np.array(t); print(f"{name}: " + ", ".join(f"{a} {np.median(d[q]):.2f} ({q.sum()} pairs)" for a, q in (("up to 10 days", t <= 10), ("10 to 60 days", (t > 10) & (t <= 60)), ("60 days to a year", (t > 60) & (t <= 365)), ("over a year", t > 365)) if q.any()))
    print("\n6. HOW LOUD must a recording be? Loud clicks a minute when it was chosen, recordings, those with a whale that counts"); has = {u[2] for u in U}
    for f in sys.argv[3:]:
        H = [(float(r["loud_a_minute"]), f"p_{r['deployment']}_{islands.whale.stamp(r['file'])}", r["place"]) for r in csv.DictReader(open(f))]; print(f"   {f}")
        for a, b in ((0, 16), (16, 30), (30, 60), (60, 120), (120, 1e9)): q = [x for v, x, _ in H if a <= v < b]; print(f"   {a:3.0f} to {b:3.0f}: {len(q):3d}, {sum(x in has for x in q):3d}")
        for q in sorted({x[2] for x in H}): z = [x for _, x, p in H if p == q]; print(f"   {q}: {len(z)} recordings, {sum(x in has for x in z)} with a whale that counts")
    print(f"\n7. FAR FROM THE MIDDLE OF ITS PLACE: {FAR['all_db']:.0f} dB or {FAR['stretch']} and more")
    for p in P:
        S = [u for u in U if u[0] == p]; m = {k: np.median([M[k][u] for u in S]) for k in M}
        for u in S:
            d = {k: M[k][u] - m[k] for k in M}
            if any(abs(d[k]) >= FAR[k] for k in d): W = [r for r in R if r["recording"] == u[2]]; print(f"   {p:12s} {u[1]} {u[2]}: {d['all_db']:+.1f} dB, {d['stretch']:+.2f}; {len(W)} whales, minutes {' '.join(str(int(r['minutes'])) for r in W)}, first return {' '.join(format(r['delay_ms'], '.1f') for r in W)} ms, noise {' '.join(format(r['noise_db'], '.0f') for r in W)} dB, what comes back {' '.join(format(r['all_db'], '.0f') for r in W)}, stretch {' '.join(format(r['stretch'], '.2f') for r in W)}")
