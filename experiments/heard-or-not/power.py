"""What could the two votes detect? Made-up pages on the real list of owners. No page is scored.

python3 -I experiments/heard-or-not/power.py       (about a minute, standard library)
"""
import csv
import random
from collections import defaultdict
from pathlib import Path
from statistics import NormalDist

N = NormalDist()
owners = [r["owner"] for r in csv.DictReader((Path(__file__).parent / "frame.csv").open())]


def bootstrap(groups, rng, draws=400, tail=.0125):
    keys = list(groups)
    out = []
    for _ in range(draws):
        s = n = 0
        for k in rng.choices(keys, k=len(keys)):
            s += groups[k][0]
            n += groups[k][1]
        out.append(s / n)
    out.sort()
    return out[int(tail * draws)], out[min(draws - 1, int((1 - tail) * draws))]


def world(rng, share, pages, icc):
    cut, own, groups = N.inv_cdf(share), {}, defaultdict(lambda: [0, 0])
    for o in rng.sample(owners, pages):
        u = own.setdefault(o, rng.gauss(0, icc ** .5))
        groups[o][0] += u + rng.gauss(0, (1 - icc) ** .5) < cut
        groups[o][1] += 1
    return groups


rng = random.Random(1)
print("pages icc share | range above 50 | range below 64 | range holds the true share   (300 worlds a row)")
for pages in (60, 100, 160):
    for icc in (.05, .2):
        for share in (.50, .57, .64, .79):
            above = below = holds = 0
            for _ in range(300):
                lo, hi = bootstrap(world(rng, share, pages, icc), rng)
                above += lo > .5
                below += hi < .64
                holds += lo <= share <= hi
            print(f"{pages:5} {icc:4} {share:.2f} | {above / 3:5.0f}% | {below / 3:5.0f}% | {holds / 3:5.0f}%")
