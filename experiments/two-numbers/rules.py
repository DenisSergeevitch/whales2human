#!/usr/bin/env python3
"""The count of plan.md.

    python3 rules.py whales.csv [earlier.csv] > rules.txt        earlier.csv: the same numbers from the recordings of T-2959

Unit: one recording, the middle of its whales. The angle is taken out first (a curve of second degree in the sine of the angle, one for all places).
Do the places differ? The recordings are ranked, and the scatter between places is held against that within them (F). By chance: the places are dealt out by lot among the recordings, 20,000 times.
"""
import csv, itertools, sys
from collections import Counter, defaultdict
import numpy as np
from scipy.stats import rankdata

NOISE, CUT, LEAST, TRIES = -36., .05, 3, 20000          # dB; clicks that hit the end of the scale; recordings a place needs; lots
MAIN = [("all_db", "what comes back"), ("stretch", "the stretch")]; BESIDE = [("late_db", "late energy alone"), ("first_db", "first return alone")]


def load(f):
    R = [{k: v if k in ("place", "deployment", "recording") else float(v) for k, v in r.items()} for r in csv.DictReader(open(f))]; return [r for r in R if r["noise_db"] <= NOISE and not r["full"] > CUT]


def column(R, k): return np.array([r[k] for r in R])


def rest(R, y, out=("angle",)):
    """What is left of y when the angle (and noise and loudness, if asked) is taken out."""
    s = np.sin(np.radians(column(R, "angle"))); M = [np.ones(len(R))] + ([s, s ** 2] if "angle" in out else []) + [column(R, k) for k in out if k != "angle"]; M = np.stack(M, 1); return y - M @ np.linalg.lstsq(M, y, rcond=None)[0]


def middles(R, y, unit="recording"):
    """One value a recording (or recorder: the middle of its recordings): place, unit, value."""
    A = defaultdict(list)
    for r, v in zip(R, y): A[r["place"], r["deployment"], r["recording"]].append(v)
    A = {k: np.median(v) for k, v in A.items()}
    if unit == "recorder":
        B = defaultdict(list)
        for (p, d, _), v in A.items(): B[p, d].append(v)
        A = {k: np.median(v) for k, v in B.items() if len(v) >= LEAST}
    return [k[0] for k in A], [k[-1] for k in A], np.array(list(A.values()))


def enough(P, v, least=LEAST): n = Counter(P); k = [i for i, p in enumerate(P) if n[p] >= least]; return np.array([P[i] for i in k]), v[k]


def between(y, g, n): m = np.bincount(g, y) / n; return (n * (m - y.mean()) ** 2).sum() / ((y - m[g]) ** 2).sum()


def chance(P, v, tries=TRIES, seed=1):
    """Share of lots in which places differ as much as here."""
    g = np.unique(P, return_inverse=True)[1]; n = np.bincount(g); y = rankdata(v); a = between(y, g, n); rng = np.random.default_rng(seed); return (1 + sum(between(rng.permutation(y), g, n) >= a - 1e-12 for _ in range(tries))) / (tries + 1)


def alike(P, v):
    """Middle distance of two recordings of one place, and of two places."""
    d = np.abs(v[:, None] - v[None]); s = P[:, None] == P[None]; i = np.triu_indices(len(v), 1); return np.median(d[i][s[i]]), np.median(d[i][~s[i]])


def miss(P, v):
    """How far off is the guess for a recording, from the other recordings of its place, and from the middle of the other places?"""
    a = [abs(v[i] - np.median(v[(P == P[i]) & (np.arange(len(v)) != i)])) for i in range(len(v))]; b = [abs(v[i] - np.median([np.median(v[P == q]) for q in set(P) if q != P[i]])) for i in range(len(v))]; return np.median(a), np.median(b)


def foretell(R, Q, k):
    """Do the earlier recordings put the places in the same order? Rank correlation, all orders of the places tried."""
    old, new = ({p: np.median(v[P == p]) for p in set(P)} for P, v in (enough(*[m for i, m in enumerate(middles(x, rest(x, column(x, k)))) if i != 1]) for x in (Q, R))); s = sorted(set(old) & set(new)); a, b = (rankdata([z[p] for p in s]) for z in (old, new)); a, b = a - a.mean(), b - b.mean(); r = (a @ b) / np.sqrt((a @ a) * (b @ b)); return r, np.mean([(a @ b[list(o)]) / np.sqrt((a @ a) * (b @ b)) >= r - 1e-12 for o in itertools.permutations(range(len(s)))]), s


def verdict(p): a, b = sorted(p); return "both numbers" if b <= .05 and a <= .025 else "one number, " + MAIN[int(np.argmin(p))][1] if a <= .025 else "not shown"


if __name__ == "__main__":
    R = load(sys.argv[1]); Q = load(sys.argv[2]) if sys.argv[2:] else []; P, U, _ = middles(R, column(R, "angle")); n = Counter(P); print(f"{len(R)} whales in {len(U)} recordings of {len({r['deployment'] for r in R})} recorders at {len(n)} places; noise of every whale {NOISE:.0f} dB or less, at most {100 * CUT:.0f} of 100 clicks cut off\n")
    print("place        recorders  recordings  whales   what comes back, dB       stretch                   first return, dB    angle   (middle, and the middle half of the recordings)")
    for p in sorted(n):
        S = [r for r in R if r["place"] == p]; q = [np.quantile(middles(S, column(S, k))[2], [.5, .25, .75]) for k in ("all_db", "stretch", "first_db", "angle")]; print(f"{p:12s} {len({r['deployment'] for r in S}):9d}  {n[p]:10d}  {len(S):6d}   {q[0][0]:6.1f} ({q[0][1]:.1f} to {q[0][2]:.1f})   {q[1][0]:6.2f} ({q[1][1]:.2f} to {q[1][2]:.2f})   {q[2][0]:8.1f} ({q[2][1]:.1f} to {q[2][2]:.1f})   {q[3][0]:3.0f}")
    print("\nMAIN RULES: one place, other days. A yes: the smaller chance is .025 or less, the other .05 or less"); found = []
    for k, name in MAIN + BESIDE:
        p, _, v = middles(R, rest(R, column(R, k))); p, v = enough(p, v); c = chance(p, v); a, b = alike(p, v); m = miss(p, v); found.append(c); print(f"{'' if (k, name) in MAIN else 'beside it, '}{name}: chance {c:.5f}; two recordings of one place differ by {a:.2f}, of two places by {b:.2f}; guess for a new recording off by {m[0]:.2f} if the place is known, {m[1]:.2f} if not ({len(v)} recordings)")
    print("VERDICT:", verdict(found[:2]))
    print("\nANOTHER RECORDER at the same place. Unit: the recorder, middle of its recordings (three or more)")
    for k, name in MAIN + BESIDE:
        p, u, v = middles(R, rest(R, column(R, k)), "recorder"); p, v = enough(p, v, 1); print(f"{name}: {len(v)} recorders at {len(set(p))} places, chance {chance(p, v):.4f}") if len(v) > len(set(p)) else None
    if Q:
        print("\nTHE EARLIER RECORDINGS FORETELL: rank correlation of the places, earlier against new")
        for k, name in MAIN + BESIDE: r, c, s = foretell(R, Q, k); print(f"{name}: {r:+.2f}, chance {c:.4f} ({len(s)} places)")
    print("\nCONTROLS: chance that the places differ")
    if np.isfinite(column(R, "copy_stretch")).all():
        for name, y in (("stretch of a perfect copy (should not differ)", column(R, "copy_stretch")), ("stretch beyond that of a perfect copy", column(R, "stretch") - column(R, "copy_stretch"))): p, _, v = middles(R, rest(R, y)); p, v = enough(p, v); print(f"{name}: {chance(p, v):.5f}, middle {np.median(y):.2f}")
    p, _, v = middles(R, rest(R, column(R, "nowhere_db"))); p, v = enough(p, v); print(f"what 'comes back' where nothing can: {chance(p, v):.4f}, middle {np.median(column(R, 'nowhere_db')):.1f} dB")
    for out in ((), ("angle", "noise_db"), ("angle", "noise_db", "loud")): print(f"taken out: {', '.join(out) or 'nothing'}: " + ", ".join(f"{name} {chance(*enough(*[m for i, m in enumerate(middles(R, rest(R, column(R, k), out))) if i != 1])):.5f}" for k, name in MAIN))
    for q in sorted(n): S = [r for r in R if r["place"] != q]; print(f"without {q}: " + ", ".join(f"{name} {chance(*enough(*[m for i, m in enumerate(middles(S, rest(S, column(S, k)))) if i != 1]), 4000):.4f}" for k, name in MAIN))
