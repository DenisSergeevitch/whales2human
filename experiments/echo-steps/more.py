#!/usr/bin/env python3
"""Beside the verdicts, without a vote. Does one of them hang on one place, one recorder or one limit? Which recordings are not clean? What stands behind the marks?

    python3 more.py FOLDER counted.csv        the same tables as for count_steps.py

Written while the new sound was still being read and tried on the tables of the rehearsal, so it knows nothing of the new numbers.
"""
import csv, sys
from collections import Counter, defaultdict
import numpy as np
import count_steps as c

RUNS, LOTS = 2000, 20000
pc = lambda s: f"{100 * s[0]:5.1f} ({100 * s[1]:.1f} to {100 * s[2]:.1f})"


def counts(R, G): return {r["recording"]: (sum(q["sense"] == "1" for q in G[r["recording"]]), sum(q["sense"] == "-1" for q in G[r["recording"]])) for r in R}
def whole(n): return {k for k, (a, b) in n.items() if a >= c.LINES and b <= c.TURNED * a}


def chance(x, y, g):
    """How often shuffled days within a recorder agree as well or better."""
    rng = np.random.default_rng(1); p, q = c.centred(c.rankdata(x), g), c.centred(c.rankdata(y), g); s = np.zeros(LOTS)
    for k in range(g.max() + 1): i = np.flatnonzero(g == k); s += rng.permuted(np.tile(q[i], (LOTS, 1)), axis=1) @ p[i]
    return (1 + np.sum(s >= p @ q - 1e-9)) / (1 + LOTS)


def four(keep, R, G, place, T, W, X, first=None):
    """The numbers of steps 1 to 4 with some of the recordings only (first: those of step 1, if they are others). T cleaned lines, W whales, X tails and wind."""
    u = [(sum(q[1] for q in h), sum(q[0] for q in h)) for r in R if r["recording"] in (first or keep) and (h := c.halves(G[r["recording"]]))]; o = []
    s = c.share(u, ) if u else (np.nan,) * 3; o.append(f"false {pc(s)}")
    v = list(c.group([r for r in T if r["recording"] in keep], "recording").values())
    if v: d = c.share([(sum(int(q["new"]) for q in g), len(g)) for g in v]); o.append(f"gone {pc(d)}, 13 ms three times {100 * sum(int(q['three']) for g in v for q in g) / sum(map(len, v)):.0f}")
    w = [x for x in W if x[0] in keep]; names = sorted({x[0] for x in w}); at = [np.array([i for i, x in enumerate(w) if x[0] == n]) for n in names]; g = np.unique([x[1] for x in w], return_inverse=True)[1] if w else np.zeros(0, int)
    if len(w) > 3: a, b = (np.array([x[i] for x in w]) for i in (2, 3)); r = c.drawn(names, lambda i: (lambda k: c.tie(a[k], b[k], g[k]))(np.concatenate([at[j] for j in i])), level=(.01, .99), runs=RUNS); o.append(f"distance {r[0]:+.2f} ({r[1]:+.2f} to {r[2]:+.2f}), {len(w)} whales")
    x = [q for q in X if q["rec"] in keep]; n = Counter(q["dep"] for q in x); x = [q for q in x if n[q["dep"]] > 1]
    if len(x) > 3: a, b = (np.array([q[k] for q in x]) for k in ("tail", "wind")); g = np.unique([q["dep"] for q in x], return_inverse=True)[1]; o.append(f"waves {c.tie(a, b, g):+.2f}, chance {chance(a, b, g):.4f}, {len(x)} recordings")
    return " | ".join(o)


def main():
    R = [r for r in c.table("recordings") if not r["error"]]; place = {r["recording"]: r["place"] for r in R}; dep = {r["recording"]: r["deployment"] for r in R}; G = c.group(c.table("lines"), "recording"); n = counts(R, G); clean = whole(n); P = [p for p in c.ORDER if p in place.values()]
    T, W, X = [r for r in c.table("cleaned") if r["recording"] in clean], c.whales_away(clean, place), c.tails_and_wind(clean, place); every = dict.fromkeys(sorted(place)); go = lambda name, keep: print(f"   {name:34s} {four(keep, R, G, place, T, W, X)}")
    print("A  ONE PLACE LEFT OUT. False lines and lines gone for 100, distance and waves as rank with its range (99 of 100 on either side) or chance"); go("all", every); [go("without " + p, {k for k in every if place[k] != p}) for p in P]

    print("\nB  ONE RECORDER LEFT OUT: the least and the most that each number becomes"); D = sorted(set(dep.values())); V = []
    for d in D:
        k = {q for q in every if dep[q] != d}; u = [(sum(q[1] for q in h), sum(q[0] for q in h)) for r in k if (h := c.halves(G[r]))]; t = [r for r in T if r["recording"] in k]; w = [x for x in W if x[0] in k]; x = [q for q in X if q["dep"] != d]; g = np.unique([q[1] for q in w], return_inverse=True)[1]; h = np.unique([q["dep"] for q in x], return_inverse=True)[1]
        V.append((100 * sum(a for a, _ in u) / sum(b for _, b in u), 100 * np.mean([int(r["new"]) for r in t]), c.tie(np.array([q[2] for q in w]), np.array([q[3] for q in w]), g), c.tie(np.array([q["tail"] for q in x]), np.array([q["wind"] for q in x]), h) if len(x) > 3 else np.nan))
    for i, name in enumerate(("false lines for 100", "lines gone of 100", "distance, rank", "waves, rank")): v = [q[i] for q in V]; a, b = np.nanargmin(v), np.nanargmax(v); print(f"   {name:22s} {v[a]:+.2f} without {D[a]} to {v[b]:+.2f} without {D[b]}")

    print("\nC  OTHER LIMITS FOR A CLEAN RECORDING. Lines at least; turned round for each line at most (the plan: 5 and .20). Tighter ones for all four steps, looser ones for step 1 only")
    old = c.LINES, c.TURNED
    for a, b in ((5, .2), (3, .2), (8, .2), (12, .2), (20, .2), (5, .1), (5, .05), (5, .3), (5, .5)):
        c.LINES, c.TURNED = a, b; k = whole(n); print(f"   {a:2d} lines, {b:.2f}: {len(k):3d} clean | {four(k, R, G, place, *((T, W, X) if a >= 5 and b <= .2 else ([], [], [])), every)}")
    c.LINES, c.TURNED = old; u = [(sum(q['sense'] == '-1' for q in G[k]), sum(q['sense'] == '1' for q in G[k])) for k in every]; print("   every recording, clean or not:", c.say(c.share(u)))
    for s in (7, 7.5, 8, 8.5):
        H = {k: [q for q in v if float(q["score"]) >= s] for k, v in G.items()}; u = [(sum(q[1] for q in h), sum(q[0] for q in h)) for k in every if (h := c.halves(H.get(k, [])))]; print(f"   only lines with a score of {s:3.1f} or more: {c.say(c.share(u))}" if u else "")

    print("\nD  WHICH RECORDINGS ARE NOT CLEAN? lines/turned round")
    for p in P:
        K = [k for k in sorted(every) if place[k] == p and k not in clean]; few = [k for k in K if n[k][0] < c.LINES and n[k][1] <= 1]; print(f"   {p:12s} {sum(place[k] == p for k in clean):3d} of {sum(place[k] == p for k in every):3d} clean; {len(few)} have too few lines, {len(K) - len(few)} too many false ones: " + ", ".join(f"{k[2:]} {n[k][0]}/{n[k][1]}" for k in K if k not in few))

    print("\nE  EVERY RECORDER: recordings, clean ones, lines, false ones, lines gone, whales, rank of distance, tails, rank of waves")
    for d in sorted(D, key=lambda d: (P.index(next(place[k] for k in every if dep[k] == d)), d)):
        k = [q for q in every if dep[q] == d]; t = [r for r in T if dep[r["recording"]] == d]; w = [x for x in W if dep[x[0]] == d]; x = [q for q in X if q["dep"] == d]; one = lambda a, b: c.tie(np.array(a), np.array(b), np.zeros(len(a), int)) if len(a) > 3 else np.nan
        print(f"   {d:14s} {len(k):3d} {sum(q in clean for q in k):3d} {sum(n[q][0] for q in k):5d} {sum(n[q][1] for q in k):4d}   {sum(int(r['new']) for r in t):4d} of {len(t):4d}   {len(w):3d} {one([q[2] for q in w], [q[3] for q in w]):+.2f}   {len(x):3d} {one([q['tail'] for q in x], [q['wind'] for q in x]):+.2f}")

    print("\nF  LINES THAT ARE LEFT after the cleaning, by delay, score and drift")
    for name, key, cuts in (("delay, ms", "ms", (25, 50, 80, 120, 200, 9999)), ("score", "score", (7, 7.5, 8, 8.5, 99)), ("drift, ms a second", "way", (0, .05, .3, .7, 1.3, 9))):
        print("   " + name + ": " + "; ".join(f"{a:g} to {b:g}: {sum(int(r['new']) for r in q)} of {len(q)} gone, three times {sum(int(r['three']) for r in q)}, once {sum(int(r['old']) for r in q)}, control {sum(int(r['beside']) for r in q)}" for a, b in zip(cuts, cuts[1:]) if (q := [r for r in T if a <= abs(float(r[key])) < b])))

    print("\nG  DISTANCE with other depths of the whales, other tones, and the loudness"); M = defaultdict(list); [M[r["recording"], r["whale"]].append(r) for r in c.table("minutes") if r["recording"] in clean]; g = np.unique([place[k] for k, _ in M], return_inverse=True)[1]; old = c.WHALE
    for z in (200, 300, 430, 600, 800, 1000): c.WHALE = float(z); q = c.whales_away(clean, place); print(f"   whales {z:4d} m deep, never below .8 of the microphone: rank {c.tie(np.array([x[2] for x in q]), np.array([x[3] for x in q]), g):+.2f}, {c.slope(*(lambda a, b, h: (a[a <= 2], b[a <= 2], h[a <= 2]))(np.array([x[2] for x in q]), np.array([x[3] for x in q]), g)):+.1f} dB a km up to 2 km")
    c.WHALE = old; q = c.whales_away(clean, place); a = np.array([x[2] for x in q]); e = np.array([[np.mean([float(m[f"band{i}"]) for m in v]) for i in range(6)] for v in M.values()]); edge = "3 6 10 16 25 40 60".split()
    print("   other tones, high less low, kHz: " + ", ".join(f"{edge[j]}-{edge[j + 1]} less {edge[i]}-{edge[i + 1]} {c.tie(a, e[:, j] - e[:, i], g):+.2f}" for i in range(6) for j in range(i + 1, 6))); print(f"   loudness alone {c.tie(a, np.array([x[4] for x in q]), g):+.2f}")
    for lo, hi in ((0, 1), (1, 2), (2, 4), (4, 99)): k = (a >= lo) & (a < hi); y = np.array([x[3] for x in q]) - np.array([np.median([x[3] for x in q if x[1] == p]) for p in [x[1] for x in q]]); print(f"   {lo} to {hi if hi < 99 else '..'} km: {k.sum():3d} whales, high tones {np.median(y[k]) if k.any() else np.nan:+.1f} dB beside the middle of their place")

    print("\nH  WAVES: every recorder with two recordings or more, tail (ln, 200 ms) against wind (m/s)")
    for d in sorted({x["dep"] for x in X}): q = sorted((x for x in X if x["dep"] == d), key=lambda x: x["wind"]); print(f"   {d:14s} " + " ".join(f"{x['wind']:.1f}:{x['tail']:+.2f}" for x in q))
    for least in (3, 5, 8, 12):
        old = c.PIECES; c.PIECES = least; x = c.tails_and_wind(clean, place); c.PIECES = old; a = lambda k: np.array([q[k] for q in x]); h = np.unique(a("dep"), return_inverse=True)[1]; print(f"   {least:2d} tails or more: {len(x)} recordings of {h.max() + 1} recorders, wind {c.tie(a('tail'), a('wind'), h):+.2f}, chance {chance(a('tail'), a('wind'), h):.4f}; noise out {c.left(a('tail'), a('wind'), a('noise'), h):+.2f}; the click itself {c.tie(a('click'), a('wind'), h):+.2f}")

    print("\nI  TWO NUMBERS with fewer or more recordings of a hydrophone in both tables, and each hydrophone left out"); A, B = c.units(c.whales(c.KNOWN)), c.units(c.whales(sys.argv[2])); C, Q = (c.units(c.whales(f), ("noise_db", "loud")) for f in (c.KNOWN, sys.argv[2]))
    for least in (1, 2, 3, 4, 5):
        K = [u for u in sorted(A) if u in B and min(A[u][0], B[u][0]) >= least]
        if len(K) < 4: continue
        f = lambda a, b, i, S=K: c.tie(np.array([a[u][i] for u in S]), np.array([b[u][i] for u in S]), np.zeros(len(S), int)); g = np.random.default_rng(2); p = lambda i: (1 + sum(c.tie(np.array([A[u][i] for u in K]), g.permutation([B[u][i] for u in K]), np.zeros(len(K), int)) >= f(A, B, i) - 1e-12 for _ in range(4000))) / 4001
        one = lambda i: [f(A, B, i, [v for v in K if v != u]) for u in K]; print(f"   {least} recordings: {len(K):2d} hydrophones; what comes back {f(A, B, 1):+.2f} (chance {p(1):.4f}; one left out {min(one(1)):+.2f} to {max(one(1)):+.2f}; noise and loudness out {f(C, Q, 1):+.2f}), the stretch {f(A, B, 2):+.2f} (chance {p(2):.4f}; one left out {min(one(2)):+.2f} to {max(one(2)):+.2f}; noise and loudness out {f(C, Q, 2):+.2f})")


    print("\nJ  ARE THE FALSE LINES FALSE? If an echo is louder than its click, the search with time turned round starts at the echo and finds the click before it, at the same delay. Lines turned round that have a line in the right sense within 15 s and 3 ms, by chance: with the delays of the next recording")
    hit = lambda q, V: any(abs(float(v["mid_s"]) - float(q["mid_s"])) <= 15 and abs(float(v["ms"]) + float(v["way"]) * (float(q["mid_s"]) - float(v["mid_s"])) - float(q["ms"])) <= 3 for v in V); K = sorted(every); F, B = ({k: [q for q in G[k] if q["sense"] == s] for k in K} for s in ("1", "-1"))
    for p in P + ["all"]:
        k = [i for i, q in enumerate(K) if p in ("all", place[q]) and q in clean]; o = [q for i in k for q in B[K[i]]]; print(f"   {p:12s} clean recordings: {sum(hit(q, F[K[i]]) for i in k for q in B[K[i]])} of {len(o)} are such mirror images, by chance {np.mean([sum(hit(q, F[K[(i + j) % len(K)]]) for i in k for q in B[K[i]]) for j in (1, 2, 3)]):.0f}") if o else None


if __name__ == "__main__": main()
