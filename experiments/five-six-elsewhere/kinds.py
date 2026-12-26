"""Chosen after the score, for a comment by @crimeacs on the pull request: how much of the link is WHICH kinds of coda a group uses,
and how much is how late it ends the SAME kind?      python3 -I kinds.py CARIBBEAN.xlsx MEDITERRANEAN.csv

Each clan's calls of one length are parted into K kinds by k-means on their gaps divided by the length of the call, best of 5 starts.
A call's lean is then the mean lean of its kind in the clan, plus the rest. Groups are compared on each part with the test of the study.
Standard library only, about two minutes."""
import collections
import importlib.util
import math
import pathlib
import random
import sys

spec = importlib.util.spec_from_file_location("five_six", pathlib.Path(__file__).with_name("five_six.py"))
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)


def near(p, C):
    return min(range(len(C)), key=lambda j: sum((a - b) ** 2 for a, b in zip(p, C[j])))


def kmeans(P, k, rng):
    best = None
    for _ in range(5):
        C = [rng.choice(P)]
        while len(C) < k:                                     # first centres far from each other, by chance
            d = [min(sum((a - b) ** 2 for a, b in zip(p, c)) for c in C) for p in P]
            C.append(rng.choices(P, d)[0])
        for _ in range(60):
            L = [near(p, C) for p in P]
            new = []
            for j in range(k):
                Q = [p for p, l in zip(P, L) if l == j]
                new.append(tuple(map(S.mean, zip(*Q))) if Q else C[j])
            if new == C:
                break
            C = new
        cost = sum(sum((a - b) ** 2 for a, b in zip(p, C[l])) for p, l in zip(P, L))
        if best is None or cost < best[0]:
            best = cost, L
    return best[1]


rows = S.once(S.caribbean(sys.argv[1])[0] + S.greece(sys.argv[2])[0])
keep, T = S.table(rows)
strata = [k[0] for k in keep]
rng = random.Random(S.SEED)
r, p = S.test([S.mean([S.lean(g) for g in T[k][5]]) for k in keep], [S.mean([S.lean(g) for g in T[k][6]]) for k in keep], strata, rng, 9999)
print(f"{len(keep)} groups, whole lean: link {r:+.3f}, p {p:.4f}")
for k in (3, 4, 5, 6, 8, 10):
    for start in (1, 2):
        kr = random.Random(100 * k + start)
        part = {n: {} for n in (5, 6)}
        left = []
        for n in (5, 6):
            for clan in sorted(set(strata)):
                calls = [(g, c) for g in keep if g[0] == clan for c in T[g][n]]
                L = kmeans([tuple(x / sum(c) for x in c) for _, c in calls], k, kr)
                y = [S.lean(c) for _, c in calls]
                by = collections.defaultdict(list)
                for l, a in zip(L, y):
                    by[l].append(a)
                m = {l: S.mean(v) for l, v in by.items()}
                left.append(sum((a - m[l]) ** 2 for l, a in zip(L, y)) / sum((a - S.mean(y)) ** 2 for a in y))
                A, B = collections.defaultdict(list), collections.defaultdict(list)
                for (g, _), l, a in zip(calls, L, y):
                    A[g].append(m[l])
                    B[g].append(a - m[l])
                for g in A:
                    part[n][g] = S.mean(A[g]), S.mean(B[g])
        out = [S.test([part[5][g][i] for g in keep], [part[6][g][i] for g in keep], strata, rng, 9999) for i in (0, 1)]
        print(f"{k:2d} kinds, start {start}: which kinds are used {out[0][0]:+.3f} (p {out[0][1]:.4f}) | same kind, ended later {out[1][0]:+.3f} (p {out[1][1]:.4f}) | spread left inside the kinds {S.mean(left):.0%}")
