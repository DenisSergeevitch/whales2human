"""Second calculation, no shared code. Usage: check.py S02.csv  (standard library)

Mean distance of all pairs of types of a clan, for each number of clicks. Random clans draw their types
from all types in use, a type that more clans use being drawn more often. Median over clans.
"""
import csv
import itertools
import math
import random
import statistics as st
import sys
from collections import defaultdict

random.seed(5)
calls, dates, total = defaultdict(list), defaultdict(set), defaultdict(int)
for r in csv.DictReader(open(sys.argv[1], encoding="utf-8-sig", errors="replace", newline="")):
    if len(r["date"]) == 10 and r["clan_name"] not in ("", "NA", "#N/A"):
        if r["coda_type"] in ("", "NA", "#N/A"):
            continue
        n = int(float(r["nclicks"]))
        gaps = [float(r[f"ICI{i}"] or 0) for i in range(1, n)]
        key = r["clan_name"], n, r["coda_type"]
        calls[key].append(gaps)
        dates[key].add(r["date"])
        total[r["clan_name"]] += 1
use, every = defaultdict(list), defaultdict(list)
for (clan, n, kind), v in calls.items():
    every[n, kind] += v
    if len(v) >= 10 and len(dates[clan, n, kind]) >= 3 and len(v) >= .005 * total[clan]:
        use[clan, n].append(kind)
place = {k: [math.log(max(st.median(x), 1e-4)) for x in zip(*v)] for k, v in every.items()}


def width(n, kinds):
    d = [math.dist(place[n, a], place[n, b]) / math.sqrt(n - 1) for a, b in itertools.combinations(kinds, 2)]
    return st.fmean(math.log(x) for x in d)


popular = defaultdict(list)
for (clan, n), kinds in use.items():
    popular[n] += kinds


def draw(n, m):
    got = set()
    while len(got) < m:
        got.add(random.choice(popular[n]))
    return list(got)


rows = {k: v for k, v in use.items() if len(v) >= 2 and len(set(popular[k[1]])) >= 3}
chance = {k: [width(k[1], draw(k[1], len(v))) for _ in range(400)] for k, v in rows.items()}
clans = sorted({c for c, _ in rows})


def by_clan(value):
    return {c: st.fmean(value(k) - st.fmean(chance[k]) for k in rows if k[0] == c) for c in clans}


real = by_clan(lambda k: width(k[1], rows[k]))
fake = [st.median(by_clan(lambda k: random.choice(chance[k])).values()) for _ in range(2000)]
now = st.median(real.values())
print("distance of all pairs against chance:", ", ".join(f"{c} x{math.exp(v):.2f}" for c, v in real.items()))
print(f"median clan x{math.exp(now):.2f}, two-sided p {(1 + sum(abs(f) >= abs(now) for f in fake)) / 2001:.4f}")
