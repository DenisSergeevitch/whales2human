#!/usr/bin/env python3
"""Beside the count, no part of the rules, so nothing here is a test: python3 after.py whales.csv earlier.csv read_again.csv > after.txt

1. How sure are the numbers of each place? The recordings of a place are drawn again by lot, 5,000 times; 95 of 100 middles lie in the range.
2. How much of the scatter between recordings goes with the place? And the same with every place drawn again.
3. Is it the place, or do some whales just stay for some days? Two recordings of one place, few days and many days apart.
4. Do the two numbers say the same? 5. How many recordings does a place need? 6. Other limits for noise, clipped clicks and minutes.
7. 21 hours of T-2959 read again from beginning to end with the programs of this test (read_again.csv, hours in known_hours.csv): the same numbers?
8. 87 of the 217 hours had been opened before for another question (T-2975, the echo remover). Both rules without them, and with them alone (note in plan.md).
"""
import csv, sys
from collections import Counter
from datetime import datetime, timezone
import numpy as np
from scipy.stats import rankdata, spearmanr
import gulf
import rules
from rules import chance, column, enough, middles, rest

PAIR = ("all_db", "what comes back, dB"), ("stretch", "the stretch")
when = lambda rec: datetime.strptime("_".join(rec.split("_")[-2:]), "%Y%m%d_%H%M%S").replace(tzinfo=timezone.utc).timestamp() / 86400


def level(R, k):
    """One value a recording, the angle taken out, but on the scale of the number itself (as at the middle angle)."""
    y = column(R, k); return middles(R, rest(R, y) + np.median(y))


def share(P, v):
    """Part of the scatter between recordings that goes with the place (one-way, corrected for the number of recordings)."""
    u, g, n = np.unique(P, return_inverse=True, return_counts=True); m = np.bincount(g, v) / n; a, N = len(u), len(v); b = (n * (m - v.mean()) ** 2).sum() / (a - 1); w = ((v - m[g]) ** 2).sum() / (N - a); q = (N - (n ** 2).sum() / N) / (a - 1); return (b - w) / (b + (q - 1) * w), np.sqrt(w)


if __name__ == "__main__":
    R, Q = rules.load(sys.argv[1]), rules.load(sys.argv[2]); rng = np.random.default_rng(5); n = Counter(middles(R, column(R, "angle"))[0]); days = lambda S: len({r["recording"].split("_")[-2] for r in S})
    print("1. EACH PLACE, the angle taken out; in brackets the range of the middle if the recordings are drawn again\n\nplace        recordings  days  whales   what comes back, dB          the stretch              recordings of T-2959: dB, stretch")
    for p in sorted(n):
        z = [];
        for k, _ in PAIR: q, _, v = level(R, k); v = v[np.array(q) == p]; b = np.median(v[rng.integers(0, len(v), (5000, len(v)))], 1); z.append((np.median(v), *np.quantile(b, [.025, .975])))
        old = [level(Q, k) for k, _ in PAIR]; o = [v[np.array(q) == p] for q, _, v in old]; S = [r for r in R if r["place"] == p]
        print(f"{p:12s} {n[p]:9d} {days(S):6d} {len(S):7d}   {z[0][0]:6.1f} ({z[0][1]:.1f} to {z[0][2]:.1f})   {z[1][0]:9.2f} ({z[1][1]:.2f} to {z[1][2]:.2f})   " + (f"{len(o[0]):4d}: {np.median(o[0]):6.1f}, {np.median(o[1]):.2f}" if len(o[0]) else "   none"))
    print("\n2. PART OF THE SCATTER between recordings that goes with the place; range with the places drawn again")
    for k, name in PAIR:
        P, _, v = level(R, k); P, v = enough(P, v); s, w = share(P, v); u = sorted(set(P)); B = []
        for _ in range(4000):
            d = rng.integers(0, len(u), len(u)); x = [v[P == u[i]] for i in d]; x = [a[rng.integers(0, len(a), len(a))] for a in x]; B.append(share(np.concatenate([[str(j)] * len(a) for j, a in enumerate(x)]), np.concatenate(x))[0])
        print(f"{name}: {s:.2f} ({np.quantile(B, .025):.2f} to {np.quantile(B, .975):.2f}); two recordings of one place scatter by {w:.2f} about their middle")
    print("\n3. TIME BETWEEN two recordings of one place: middle difference")
    for k, name in PAIR:
        P, U, v = level(R, k); P = np.array(P); t = np.array([when(u) for u in U]); i, j = np.triu_indices(len(v), 1); same = P[i] == P[j]; d, g = np.abs(v[i] - v[j]), np.abs(t[i] - t[j]); say = lambda q: f"{np.median(d[q]):.2f} ({q.sum()} pairs)" if q.any() else "none"
        print(f"{name}: same place up to 10 days apart {say(same & (g <= 10))}, 10 to 60 days {say(same & (g > 10) & (g <= 60))}, over 60 days {say(same & (g > 60))}; other places {say(~same)}")
        q = same & (g <= 10); print(f"   chance with only one recording of a place in every 30 days: " + ", ".join(f"{chance(*enough(P[s], v[s]), 4000):.4f} ({len(s)})" for s in [np.array([a for a in o if keep.setdefault((P[a], int((t[a] + off) // 30)), a) == a]) for off in (0, 15) for keep in [{}] for o in [rng.permutation(len(v))]]))
    a, b = (level(R, k) for k, _ in PAIR); pa = np.array(a[0]); print(f"\n4. THE TWO NUMBERS AGAINST EACH OTHER: rank correlation of the recordings {spearmanr(a[2], b[2])[0]:+.2f}, of the middles of the places {spearmanr([np.median(a[2][pa == p]) for p in sorted(n)], [np.median(b[2][pa == p]) for p in sorted(n)])[0]:+.2f}")
    print("\n5. HOW MANY RECORDINGS for the middle of a place: 95 of 100 middles of so many recordings lie within")
    for k, name in PAIR:
        P, _, v = level(R, k); P = np.array(P); d = np.concatenate([v[P == p] - np.median(v[P == p]) for p in n if n[p] >= 5]); print(f"{name}: " + ", ".join(f"{m} recordings {np.quantile(np.abs(np.median(rng.choice(d, (8000, m)), 1)), .95):.2f}" for m in (1, 3, 5, 10, 20)))
    print("\n6. OTHER LIMITS: chance that the places differ")
    A = [{k: x if k in ("place", "deployment", "recording") else float(x) for k, x in r.items()} for r in csv.DictReader(open(sys.argv[1]))]
    for noise in (-34, -36, -38):
        for cut in (.02, .05, 1.1):
            for least in (3, 5):
                S = [r for r in A if r["noise_db"] <= noise and not r["full"] > cut and r["minutes"] >= least]; out = [f"{name.split(',')[0]} {chance(*enough(*[m for i, m in enumerate(middles(S, rest(S, column(S, k)))) if i != 1]), 4000):.4f}" for k, name in PAIR]; print(f"noise {noise} dB or less, at most {min(cut, 1) * 100:.0f} of 100 clicks cut off, {least} minutes or more: {len(S)} whales, {len({r['recording'] for r in S})} recordings: " + ", ".join(out) + ("   <- the plan" if (noise, cut, least) == (-36, .05, 3) else ""))
    print("\n7. THE SAME HOURS READ TWICE: middle whale of an hour, first and second reading"); A = rules.load(sys.argv[3]); Z = []; start = {r["recording"]: float(r["call_clock"]) / 60 - 68 for r in csv.DictReader(open(gulf.HERE.parent / "seabed-copy" / "recordings.csv")) if r["call_clock"]}      # a recording of T-2959 begins 68 minutes before its call
    for u in sorted({r["recording"] for r in A}):
        a = [r for r in A if r["recording"] == u]; hour = when(u) * 1440; b = [r for r in Q if r["deployment"] == a[0]["deployment"] and 0 <= start[r["recording"]] + r["minute"] - hour <= 60]
        if b: Z.append([[np.median([r[k] for r in s]) for k in ("all_db", "stretch", "first_db")] for s in (b, a)])
    Z = np.array(Z); print(f"{len(Z)} hours with whales that count in both. " + "; ".join(f"{name}: middle difference {np.median(np.abs(Z[:, 0, i] - Z[:, 1, i])):.2f}, rank correlation {spearmanr(Z[:, 0, i], Z[:, 1, i])[0]:.2f}" for i, name in enumerate(("what comes back, dB", "the stretch", "the first return alone, dB"))))
    print("\n8. HOURS THAT T-2975 HAD OPENED for the length and the distance of the whales"); shared = {(r["deployment"], r["start"]) for r in csv.DictReader(open(gulf.HERE.parent / "distil-echoes" / "hours.csv"))}; mine = lambda r: (r["deployment"], "_".join(r["recording"].split("_")[-2:])) in shared
    for name, S in (("without them", [r for r in R if not mine(r)]), ("with them alone", [r for r in R if mine(r)])):
        if S: print(f"{name}: {len(S)} whales in {len({r['recording'] for r in S})} recordings; chance that the places differ: " + ", ".join(f"{label.split(',')[0]} {chance(*enough(*[m for i, m in enumerate(middles(S, rest(S, column(S, k)))) if i != 1])):.4f}" for k, label in PAIR))
