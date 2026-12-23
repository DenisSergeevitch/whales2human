"""Independent check of the post hoc #690 type exclusion with rational probabilities."""
from collections import Counter, defaultdict
import csv
from datetime import datetime
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from math import fsum, log2
from pathlib import Path
from statistics import fmean
import sys


@lru_cache(None)
def loss(n, h, k):
    # Divide adjacent hypergeometric masses. Normalize only after building
    # the distribution, to avoid computing combinatorial coefficients.
    lo = max(0, k+h-n)
    weights = {lo: Fraction(1)}
    for j in range(lo, min(h, k)):
        weights[j+1] = weights[j]*Fraction((k-j)*(h-j), (j+1)*(n-h-k+j+1))
    den = sum(weights.values())
    return log2(2*k+27)-fsum(float(w/den)*log2(2*j+1) for j, w in weights.items())


path = Path(sys.argv[1])
if sha256(path.read_bytes()).hexdigest() != "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf":
    raise ValueError("unexpected S02")
groups = defaultdict(list)
with path.open(encoding="utf-8-sig") as f:
    data = csv.reader(f)
    next(data)
    for index, row in enumerate(data, 2):
        try:
            day = datetime.strptime(row[6], "%Y-%m-%d").date()
        except ValueError:
            continue
        gaps = list(map(Fraction, row[12:16]))
        if row[0] in ("", "#N/A") or not row[4] or int(row[10]) < 5 or min(gaps) <= 0:
            continue
        shape = "".join("-" if b/a < Fraction(9, 10) else "+" if b/a > Fraction(11, 10) else "="
                        for a, b in zip(gaps, gaps[1:]))
        groups[day.year, row[4], row[0]].append((index, day, row[2], shape))
usable = {key: rows for key, rows in groups.items() if len(rows) >= 20}
known = sorted({t for calls in usable.values() for i, d, t, x in calls if t not in ("", "#N/A")})
matches = defaultdict(dict)
for hidden in known:
    history = defaultdict(dict)
    for (year, area, clan), calls in usable.items():
        eligible = Counter(s for idx, d, t, s in calls if t not in ("", "#N/A", hidden))
        if eligible.total() >= 20:
            history[year, area][clan] = eligible
    for (year, area, clan), calls in usable.items():
        if not any(y < year and a == area and c != clan for y, a, c in usable):
            continue
        test = [(i, d, s) for i, d, t, s in calls if t == hidden]
        if not test:
            continue
        for (byear, barea), donors in history.items():
            if byear >= year or area == barea or clan not in donors or len(donors) == 1:
                continue
            union = sum(donors.values(), Counter())
            same = donors[clan]
            other = union-same
            k = min(200, same.total(), other.total())
            for i, d, s in test:
                matches[d, i][byear, barea] = [loss(h.total(), h[s], k) for h in (other, same, union)]

by_day = defaultdict(list)
for (d, i), m in matches.items():
    by_day[d].append(list(map(fmean, zip(*m.values()))))
scores = [list(map(fmean, zip(*cases))) for cases in by_day.values()]
means = list(map(fmean, zip(*scores)))
print("rows dates comparisons", len(matches), len(scores), sum(map(len, matches.values())))
print("other same union", *means)
print("gain and date wins", means[0]-means[1], sum(row[0] > row[1] for row in scores))
print("example loss and help against other clans, by CSV line")
changes = [(fmean(row[0]-row[1] for row in m.values()), i) for (d, i), m in matches.items()]
print(min(changes), max(changes))
