"""Second program for the planted worlds of supply.py, sharing no code: plain Python, exact sums over dates for the dive test.

recount.py    reads no recording
"""
import random
from itertools import product
from math import comb

random.seed(7)
DATES = [(6, 0), (0, 5), (6, 5), (3, 5), (0, 8)]                 # dives with and without a coda after leaving, T-1502


def one(dates, each, scale, hear, later=.97):
    """One world: per date (only after, only before)."""
    out = []
    for _ in range(dates):
        yes, no = random.choice(DATES)
        s = random.betavariate(yes + .5, no + .5)
        up = down = 0
        for _ in range(each):
            after, before = random.random() < later * s, random.random() < hear * scale * s
            up += after and not before
            down += before and not after
        out.append((up, down))
    return out


def dive_p(w):
    k, n = sum(u for u, _ in w), sum(u + d for u, d in w)
    return sum(comb(n, i) for i in range(k, n + 1)) / 2 ** n


def date_p(w):
    """All sign patterns of the dates, so no random flips."""
    d = [u - v for u, v in w if u != v]
    seen = sum(d)
    return sum(sum(s * x for s, x in zip(signs, d)) >= seen for signs in product((1, -1), repeat=len(d))) / 2 ** len(d)


for name, dates, each, scale, hear, n in (("deaf .25, calls as often before", 5, 4, 1, .25, 4000), ("deaf .25, never before", 5, 4, 0, .25, 4000),
                                          ("deaf .25, calls as often before", 8, 4, 1, .25, 2000), ("deaf .25, never before", 8, 4, 0, .25, 2000),
                                          ("fair ear, equal calling", 8, 4, 1, .97, 2000)):
    w = [one(dates, each, scale, hear) for _ in range(n)]
    print(f"{name:32} {dates * each} dives, {dates} dates: dives as units {sum(dive_p(x) <= .05 for x in w) / n:.0%}, dates as units {sum(date_p(x) <= .05 for x in w) / n:.0%}")
for name, hear, later in (("ear at 2 to 5 m, then 50 to 200 m", 54 / 74, 371 / 385), ("5 to 50 m, then 50 to 200 m thinned", 381 / 426, 371 / 385 * .881)):
    w = [one(8, 4, 1, hear, later) for _ in range(4000)]     # added in review
    print(f"{name}, equal calling, 8 dates of 4: dates as units {sum(date_p(x) <= .05 for x in w) / 4000:.1%}")
