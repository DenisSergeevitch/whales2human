#!/usr/bin/env python3
"""Rule 4 of plan.md. Is the sign a jump, and not a length? The first gap of 100 ms is held against the pace just before it: the middle of the four gaps before (mean of the two middle ones).

    python3 jump.py calls.csv others.csv made.csv [...]      sure forecasts with a jump and without one, comparison with counting, misreading, verdict
    python3 jump.py read SEA LIST.csv KEEP PRACTICE.csv FIRST LAST PROCESSES OUT.csv
                                                             made-up calls without a jump, as made_up.py makes them. The times of the clicks are those of the practice calls in PRACTICE.csv
                                                             (calls.csv of the practice) that have a sure forecast without a jump and no more than 25 clicks
    python3 jump.py source S01.csv                           the calls off Dominica on which W01 was found
"""
import collections, csv, sys
import numpy as np
from scipy.optimize import nnls
import count, words as W

JUMP = 1.5                                        # times the pace before it
MANY, FEW = (30, 8), (15, 5)                      # forecasts and encounters that are needed with a jump, and without one
CLASSES = 0, 1.15, 1.3, 1.5, 2, 3, 1e9
STATES = "right after a jump", "wrong after a jump", "right without", "wrong without", "no forecast"
GAPS = dict(place="gaps_ms", second="second_gaps_ms")
ms = lambda text: np.array([float(x) for x in text.split()]) / 1e3


def jump(g):
    """how many times as wide as the pace before it the first gap of 100 ms is, that pace, number of the gap; None without such a gap"""
    k = next((i for i in range(W.WAIT - 2, len(g)) if g[i] >= W.LONG), None)
    if k is None: return None
    p = float(np.median(g[k - 4:k])); return g[k] / p, p, k + 1


def state(word, g):
    if word == "no forecast": return 4
    if word not in ("right", "wrong"): return None
    j = jump(g); return None if j is None else 2 * (j[0] < JUMP) + (word == "wrong")


def tables(M, way):
    """for every made-up call: true state, state as read or None"""
    return [(state(r["truth"], ms(r["gaps_true_ms"])), state(r[way], ms(r[GAPS[way]])) if count.good(r) else None) for r in M if r["order"] != "lot" and r["truth"] in count.WORDS]


def matrix(T):
    A, n = np.zeros((5, 5)), np.zeros(5)
    for true, seen in T:
        n[true] += 1
        if seen is not None: A[seen, true] += 1
    return A / np.maximum(n, 1), n


def put_right(n, A):
    """share of right forecasts after a jump and without one, once the misreading is taken out"""
    x, _ = nnls(A, np.asarray(n, float)); return [x[i] / (x[i] + x[i + 1]) if x[i] + x[i + 1] > 0 else np.nan for i in (0, 2)]


def beside(Q):
    """as in count.counting: unit, jump, right or not, share of the calls beside it that end within two clicks"""
    B = collections.defaultdict(list); o = []
    for u, g, p in Q: B[u].append((g, p))
    for u, G in B.items():
        for g, p in G:
            j = jump(g)
            if j is None: continue
            k = j[2]; t = g[:k].sum(); P = [(abs(q[:k].sum() - t) + 4 * abs(r - p), len(q) - k <= 2) for q, r in G if k <= len(q) < count.LONGEST and q[7:k].max() < W.LONG and abs(q[:k].sum() - t) <= .1 and abs(r - p) <= .01]
            if P: P.sort(key=lambda x: x[0]); o.append((u, j[0], len(g) - k <= 2, float(np.mean([h for _, h in P[:3]]))))
    return o


def draw(E, tries=2000, seed=1):
    """numbers of the five states when whole encounters are drawn again"""
    g = np.random.default_rng(seed); N = np.array(list(E.values()), float)
    for _ in range(tries): yield N[g.integers(0, len(N), len(N))].sum(0)


def main(calls, others, *made):
    R, M = count.table(calls, others), [r for m in made for r in csv.DictReader(open(m))]; low, mended, few = [], [], False
    for way, col in (("place", "g"), ("second", "g2")):
        E = collections.defaultdict(lambda: np.zeros(5)); F = []
        for r in R:
            s = state(r[way], r[col])
            if s is None: continue
            u = r["sea"], r["encounter"]; E[u][s] += 1
            if s < 4: F.append((u, *jump(r[col])[:2], r[way] == "right"))
        N = sum(E.values()); d = lambda n: n[0] / (n[0] + n[1]) - n[2] / (n[2] + n[3]) if n[0] + n[1] and n[2] + n[3] else np.nan; units = [sum(v[i] + v[i + 1] > 0 for v in E.values()) for i in (0, 2)]
        print(f"\n{count.WAYS[way]}: {len(F)} sure forecasts\n   after a jump right {N[0]:.0f} of {N[0] + N[1]:.0f} = {N[0] / max(1, N[0] + N[1]):.3f} in {units[0]} encounters, without one {N[2]:.0f} of {N[2] + N[3]:.0f} = {N[2] / max(1, N[2] + N[3]):.3f} in {units[1]}")
        few |= N[0] + N[1] < MANY[0] or units[0] < MANY[1] or N[2] + N[3] < FEW[0] or units[1] < FEW[1]; D = [d(n) for n in draw(E)]; a, b = np.nanpercentile(D, (2.5, 97.5)); low.append(a); print(f"   difference {d(N):+.3f} ({a:+.3f} to {b:+.3f})")
        for sea in dict.fromkeys(u[0] for u in E): n = sum(v for u, v in E.items() if u[0] == sea); print(f"      {sea:8s} {n[0]:.0f} of {n[0] + n[1]:.0f}, {n[2]:.0f} of {n[2] + n[3]:.0f}")
        both = [v for v in E.values() if v[0] + v[1] and v[2] + v[3]]; w = [1 / (1 / (v[0] + v[1]) + 1 / (v[2] + v[3])) for v in both]
        if both: print(f"      within the {len(both)} encounters that have both kinds, weighted by their numbers: {np.average([d(v) for v in both], weights=w):+.3f}")
        x, p, h = (np.array([f[i] for f in F], float) for i in (1, 2, 3))
        print("      first wide gap in times of the pace before it: " + ", ".join(f"{lo:g} to {hi:g}: {h[m].sum():.0f} of {m.sum()}" if hi < 1e8 else f"more: {h[m].sum():.0f} of {m.sum()}" for lo, hi in zip(CLASSES, CLASSES[1:]) for m in [(x >= lo) & (x < hi)]))
        print("      pace before it, ms: " + ", ".join(f"{lo} to {hi}: {h[m].sum():.0f} of {m.sum()}" for lo, hi in ((0, 50), (50, 60), (60, 70), (70, 80), (80, 100)) for m in [(1e3 * p >= lo) & (1e3 * p < hi)]))
        T = beside([((r["sea"], r["encounter"]), r[col], r["pace"]) for r in R])
        for name, Q in (("after a jump", [t for t in T if t[1] >= JUMP]), ("without one", [t for t in T if t[1] < JUMP])):
            gain = [t[2] - t[3] for t in Q]; unit = [str(t[0]) for t in Q]
            if len(set(unit)) > 1: a, b = count.limits(gain, unit); print(f"      {name}, every call as read: right {sum(t[2] for t in Q)} of {len(Q)}, calls that had not slowed at that click let expect {sum(t[3] for t in Q):.1f}, more by {np.mean(gain):+.3f} ({a:+.3f} to {b:+.3f}), {len(set(unit))} encounters")
        T = tables(M, way); A, n = matrix(T)
        if min(n) < 10: print("   made-up calls: too few to take the misreading out"); mended.append(np.nan); continue
        print("   made-up calls, how 100 of each kind are read (the rest is open, not found or not eligible)")
        for j in range(5): print(f"      {STATES[j]:20s} {n[j]:4.0f} calls   " + ", ".join(f"{STATES[i]} {100 * A[i, j]:.0f}" for i in range(5) if A[i, j] >= .005))
        S = put_right(N, A); g = np.random.default_rng(2); o = []
        for m in draw(E): B, _ = matrix([T[i] for i in g.integers(0, len(T), len(T))]); o.append(put_right(m, B))
        o = np.array(o); a, b = np.nanpercentile(o[:, 0] - o[:, 1], (2.5, 97.5)); mended.append(S[0] - S[1])
        print(f"   with the misreading taken out: after a jump {S[0]:.3f} ({np.nanpercentile(o[:, 0], 2.5):.3f} to {np.nanpercentile(o[:, 0], 97.5):.3f}), without one {S[1]:.3f} ({np.nanpercentile(o[:, 1], 2.5):.3f} to {np.nanpercentile(o[:, 1], 97.5):.3f}), difference {S[0] - S[1]:+.3f} ({a:+.3f} to {b:+.3f})")
    print("\nVERDICT 4: " + ("too few forecasts, " if few else "") + ("not held" if max(low) <= 0 else "undecided, the readers differ" if min(low) <= 0 else "held" if min(mended) > 0 else "undecided, the misreading could make the difference"))


def read(sea, table, keep, practice, first, last, procs, out):
    import made_up
    R = [ms(r["gaps_ms"]) for r in csv.DictReader(open(practice)) if r["place"] in ("right", "wrong") and int(r["clicks"]) <= count.LONGEST]; slow = [g.tolist() for g in R if jump(g)[0] < JUMP]; print(len(slow), "calls lend their times")
    made_up.times, made_up.ORDERS = lambda _: slow, ("as",); made_up.read(sea, table, None, keep, first, last, procs, out)


def source(path):
    import made_up
    J = [(jump(np.array(g)), g) for g in made_up.times(path)]; J = [(j, len(g) - j[2] <= 2) for j, g in J if j]; m = [j[0] >= JUMP for j, _ in J]
    print(f"{len(J)} forecasts off Dominica, {sum(h for _, h in J)} right. The first wide gap is {JUMP:g} times the pace before it or more in {sum(m)}; the pace before it is {1e3 * min(j[1] for j, _ in J):.0f} to {1e3 * max(j[1] for j, _ in J):.0f} ms")


if __name__ == "__main__": read(*sys.argv[2:10]) if sys.argv[1] == "read" else source(sys.argv[2]) if sys.argv[1] == "source" else main(*sys.argv[1:])
