"""Separate source recount via probability recurrences, without binomial coefficients."""
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from math import fsum, log2
from pathlib import Path
from statistics import fmean
import csv
import sys


def integral(n, hits, k):
    # Start at the mode and march down and up by adjacent probability ratios.
    p = {(k+1)*(hits+1)//(n+2): 1.}
    mode = next(iter(p))
    for j in range(mode, max(0, k+hits-n), -1):
        p[j-1] = p[j]*j*(n-hits-k+j)/((hits-j+1)*(k-j+1))
    for j in range(mode, min(k, hits)):
        p[j+1] = p[j]*(hits-j)*(k-j)/((j+1)*(n-hits-k+j+1))
    return log2(2*k+27)-fsum(v*log2(2*i+1) for i, v in p.items())/fsum(p.values())


path = Path(sys.argv[1])
assert sha256(path.read_bytes()).hexdigest() == "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
groups = defaultdict(list)
with path.open(encoding="utf-8-sig") as f:
    raw = csv.reader(f)
    next(raw)
    for line, r in enumerate(raw, 2):
        try:
            d = datetime.strptime(r[6], "%Y-%m-%d").date()
        except ValueError:
            continue
        g = list(map(Fraction, r[12:16]))
        if int(r[10]) < 5 or min(g) <= 0 or r[0] in ("", "#N/A") or not r[4]:
            continue
        shape = tuple("-" if v/u < Fraction(9, 10) else "+" if v/u > Fraction(11, 10) else "="
                      for u, v in zip(g, g[1:]))
        groups[r[4], d.year, r[0]].append((line, d, shape))
cohorts = defaultdict(dict)
for (a, y, c), cases in groups.items():
    if len(cases) >= 20:
        cohorts[a, y][c] = Counter(x for _, _, x in cases)

with open(sys.argv[2]) as f:
    detail = list(csv.DictReader(f, delimiter="\t"))
rows = {(int(r["line"]), r["donor_area"], int(r["donor_year"])): r for r in detail}
assert len(rows) == len(detail)

daily = defaultdict(dict)
for (a, y, c), cases in groups.items():
    if c not in cohorts[a, y]:
        continue
    if not any(b == a and t < y and set(v)-{c} for (b, t), v in cohorts.items()):
        continue
    for (b, t), donors in cohorts.items():
        if b == a or t >= y or c not in donors or len(donors) < 2:
            continue
        pool = sum(donors.values(), Counter())
        same = donors[c]
        other = pool-same
        k = min(200, same.total(), other.total())
        tables = [{s: integral(h.total(), h[s], k) for s in cohorts[a, y][c]} for h in [same, other, pool]]
        for line, d, s in cases:
            row = rows.pop((line, b, t))
            costs = [table[s] for table in tables]
            for label, value in zip(("same", "other", "pooled"), costs):
                assert abs(value-float(row[label])) < 1e-11
            daily[d].setdefault(line, {})[b, t] = costs
assert not rows
contributions = defaultdict(list)
byday = []
for d, calls in daily.items():
    day = []
    for matches in calls.values():
        day.append(list(map(fmean, zip(*matches.values()))))
        for key, (a, b, c) in matches.items():
            contributions[key].append((b-a)/(len(matches)*len(calls)*len(daily)))
    byday.append(list(map(fmean, zip(*day))))
print(len(detail), "matches agree", sum(map(len, daily.values())), "calls", len(daily), "dates")
print(*map(fmean, zip(*byday)))
weights = list(map(fsum, contributions.values()))
# Flipping a subset can only improve the sum when that subset has nonpositive mass.
tail = sum(fsum(s) <= 5e-13 for i in range(len(weights)+1) for s in combinations(weights, i))
print("sign tail", tail, 2**len(weights))
