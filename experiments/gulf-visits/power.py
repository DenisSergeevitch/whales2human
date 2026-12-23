"""Counts for all years, everything else 2010-2013: smallest ratio seen, and the ratio that merging invents."""
import sys
import numpy as np
from gulf_visits import *

rng = np.random.default_rng(20261222)
G = read(sys.argv[1])
early, late = table(G, False), table(G, True)
late = late[late[:, 1] == LARGE][:, [0, 6]]                      # starts and sites only
months = {s: np.unique(month(late[late[:, 1] == s, 0]), return_counts=True)[1] for s in range(3)}
for s in months:
    print(SITES[s], "2014-2017: large visits", months[s].sum(), "in", len(months[s]), "months, most in one month", months[s].max())
big = early[early[:, 1] == LARGE]
base = early[early[:, 1] == SMALL]


def draw_stop(n):
    """When following is cut short, from the early large visits (reversed Kaplan-Meier)."""
    x, p, left = np.unique(big[big[:, 3] == 0, 2]), [], 1.
    for t in x:
        k = ((big[:, 2] == t) & (big[:, 3] == 0)).sum() / (big[:, 2] >= t).sum()
        p.append(left * k)
        left *= 1 - k
    return rng.choice(np.r_[x, 10**6], n, p=np.r_[p, left])


def planted(r):
    """Early small visits, whole months at a time, renamed large in the later counts and shortened r times."""
    v = base.copy()
    m = month(v[:, 0])
    for s, counts in months.items():
        pool = {q: np.flatnonzero((v[:, 6] == s) & (m == q)) for q in np.unique(m[v[:, 6] == s])}
        free = list(pool)
        for n in sorted(counts, reverse=True):
            fit = [q for q in free if len(pool[q]) >= n] or [max(free, key=lambda q: len(pool[q]))]
            q = fit[rng.integers(len(fit))]
            free.remove(q)
            i = rng.choice(pool[q], min(n, len(pool[q])), replace=False)
            L, stop = np.maximum(1, np.rint(v[i, 2] / r)), draw_stop(len(i))
            v[i, 3] *= L <= stop
            v[i, 2] = np.minimum(L, stop)
            v[i, 1] = LARGE
    return v


for r in (1, 1.25, 1.5, 1.75, 2, 2.5):
    R = [compare(planted(r)) for _ in range(300)]
    lo, hi = (np.array([b + k * 1.96 * se for b, se, *_ in R]) for k in (-1, 1))
    print(f"shortened {r}: median ratio {np.exp(np.median([x[0] for x in R])):.2f}, lower limit over 1.10 in {np.mean(lo > np.log(1.1)):.0%}, "
          f"upper limit under 1 in {np.mean(hi < 0):.0%}, ends seen {np.median([x[3] for x in R]):.0f}")

for stay in ((5, 5, 5), (6, 7, 9), (7, 8, 12)):                  # hours, the same for both classes
    out = []
    for rep in range(4):
        rows = []
        for s, site in enumerate(SITES):
            N0 = G[site][0][:CUT]
            T, H = len(N0) * 4, (N0 >= 0).sum()
            on = np.zeros((2, T), bool)
            for j, (c, times) in enumerate(((SMALL, 1), (LARGE, 3))):    # three times more large visits, for precision only
                n = rng.poisson(((early[:, 1] == c) & (early[:, 6] == s)).sum() / H * T * times / ((N0 == 0).sum() / H))
                for x, l in zip(rng.integers(0, T, n), np.maximum(1, rng.exponential(stay[s] * 12, n)).astype(int)):
                    on[j, x:x + l] = True
            C = np.where(on.all(0), np.where(rng.random(T) < .5, SMALL, LARGE), on[0] * SMALL + on[1] * LARGE)
            C[rng.random(T) > .65] = 0
            v = visits((C > 0) * 10, C)
            rows.append(np.c_[v, np.full(len(v), s)])
        out.append(compare(np.vstack(rows))[0])
    print("equal true stay", stay, "h: merging alone gives ratio %.2f" % np.exp(np.mean(out)))
