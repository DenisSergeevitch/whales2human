"""How unusual is the split at 4 degrees of T-1475, once the choice of the border is counted? Published counts only, by distance of the callers."""
import random
from math import comb

NEAR, LOCAL = [2, 8, 15, 8], [35, 82, 86, 38]          # under 1.5, 1.5 to 4, 4 to 8, 8 to 15 degrees: within a second, 3 to 10 s apart
ALL = [a + b for a, b in zip(NEAR, LOCAL)]
N, K = sum(ALL), sum(NEAR)


def tails(a, n):
    """chance of a or fewer, and of a or more, near pairs among n of all N, if every pair is equally likely to be near"""
    p = [comb(K, x) * comb(N - K, n - x) / comb(N, n) for x in range(min(K, n) + 1)]
    return sum(p[:a + 1]), sum(p[a:])


def best(near):
    return min(min(tails(sum(near[:k]), sum(ALL[:k]))) for k in (1, 2, 3))


for k, d in ((1, 1.5), (2, 4), (3, 8)):
    print(f"border {d} degrees: {sum(NEAR[:k])} near and {sum(LOCAL[:k])} local pairs below, one-sided p of so few {tails(sum(NEAR[:k]), sum(ALL[:k]))[0]:.4f}")
random.seed(5)
pool, hits, seen = [b for b in range(4) for _ in range(ALL[b])], 0, {}
for _ in range(20000):
    s = tuple(map(random.sample(pool, K).count, range(4)))
    hits += seen.setdefault(s, best(s)) <= best(NEAR) + 1e-12
print(f"the best of three borders in either direction is as good in {hits / 20000:.3f} of 20,000 shuffles")
