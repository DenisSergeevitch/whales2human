"""Second calculation, no shared code. Usage: check.py S02.csv  (standard library)

Inside each clan pairs of sites are ranked by difference. Far half against near half, by distance.
Sites are dealt new positions inside their clan. No regression.
"""
import csv
import itertools
import math
import random
import statistics as st
import sys
from collections import Counter, defaultdict

random.seed(8)
site, where = defaultdict(lambda: defaultdict(list)), defaultdict(list)
for r in csv.DictReader(open(sys.argv[1], encoding="utf-8-sig", errors="replace", newline="")):
    if len(r["date"]) == 10 and r["clan_name"] not in ("", "NA", "#N/A") and r["coda_type"] not in ("", "NA", "#N/A"):
        n, key = int(float(r["nclicks"])), (r["clan_name"], r["loc"])
        site[key][n, r["coda_type"]].append([float(r[f"ICI{i}"] or 0) for i in range(1, n)])
        try:
            where[key].append((float(r["latitude"]), float(r["longitude"])))
        except ValueError:
            pass
site = {k: v for k, v in site.items() if sum(map(len, v.values())) >= 30}
spot = {k: (st.median(a for a, _ in where[k]), st.median(b for _, b in where[k])) for k in site}
form = {k: {t: [math.log(max(st.median(x), 1e-4)) for x in zip(*c)] for t, c in v.items() if len(c) >= 5} for k, v in site.items()}
share = {k: Counter({t: len(c) / sum(map(len, v.values())) for t, c in v.items()}) for k, v in site.items()}


def far(a, b):
    p, q, u, v = map(math.radians, (*a, *b))
    return math.acos(max(-1, min(1, math.sin(p) * math.sin(u) + math.cos(p) * math.cos(u) * math.cos(q - v)))) * 6371


def forms(a, b):
    both = form[a].keys() & form[b].keys()
    return st.median(math.sqrt(st.fmean((x - y) ** 2 for x, y in zip(form[a][t], form[b][t]))) for t in both) if len(both) >= 3 else None


choice = lambda a, b: sum(abs(share[a][t] - share[b][t]) for t in share[a].keys() | share[b].keys()) / 2
clans = defaultdict(list)
for k in site:
    clans[k[0]].append(k)
for name, f in (("form", forms), ("choice", choice)):
    ranked = {}
    for clan, members in clans.items():
        p = [(a, b, f(a, b)) for a, b in itertools.combinations(members, 2)]
        p = sorted((q for q in p if q[2] is not None), key=lambda q: q[2])
        if len(p) >= 4:
            ranked[clan] = {frozenset(q[:2]): i / (len(p) - 1) for i, q in enumerate(p)}

    def gap(give):
        out = []
        for ranks in ranked.values():
            d = {k: far(*(spot[give[s]] for s in k)) for k in ranks}
            half = st.median(d.values())
            a, b = [ranks[k] for k in d if d[k] > half], [ranks[k] for k in d if d[k] <= half]
            out.append((st.fmean(a) - st.fmean(b), len(d)))
        return sum(x * n for x, n in out) / sum(n for _, n in out)

    real, fake = gap({k: k for k in site}), []
    for _ in range(1500):
        give = {}
        for members in clans.values():
            give |= dict(zip(members, random.sample(members, len(members))))
        fake.append(gap(give))
    m = st.fmean(fake)
    print(f"{name:7} pairs {sum(map(len, ranked.values())):3}: far half minus near half {100 * (real - m):+.1f} rank points, p {(1 + sum(abs(x - m) >= abs(real - m) for x in fake)) / 1501:.4f}")
