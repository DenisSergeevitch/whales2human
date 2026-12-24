"""Second calculation. Usage: check.py S02.csv S01.csv  (standard library)

Error of a call: median absolute difference of neighboring gaps after dividing by the mean of
each position, times the mean gap. Slope: median over pairs of groups with the same click count
whose gaps differ by 20% or more. The interval drops one tenth of the dates at a time.
"""
import csv
import itertools
import random
import statistics as st
import sys
from collections import defaultdict
from math import log

random.seed(3)
names = (("Pacific", "loc", "date", "clan_name", "coda_type", "nclicks"), ("Dominica", None, "Date", "Clan", "CodaType", "nClicks"))
for path, (sea, place, day, clan, kind, count) in zip(sys.argv[1:3], names):
    raw = defaultdict(list)
    for r in csv.DictReader(open(path, encoding="utf-8-sig", newline="")):
        n = int(float(r[count]))
        if 5 <= n <= 10 and len(r[day]) == 10 and "NOISE" not in r[kind] and not r[kind].endswith("i"):
            g = [1000 * float(r[f"ICI{k}"] or 0) for k in range(1, n)]
            if min(g) > 0:
                raw[place and r[place], r[day].replace("-", "/"), r[clan], r[kind], n].append(g)
    groups = []
    for (where, date, *_, n), x in raw.items():
        mid = [st.median(c) for c in zip(*x)]
        x = [g for g in x if all(abs(a / m - 1) <= .5 for a, m in zip(g, mid))]
        if len(x) < 8:
            continue
        mean = [st.fmean(c) for c in zip(*x)]
        if max(mean) >= 1.3 * min(mean):
            continue
        errors = [st.median(abs(b / q - a / p) for a, b, p, q in zip(g, g[1:], mean, mean[1:])) * st.fmean(g) for g in x]
        groups.append(((where, date), n, log(st.fmean(mean)), log(st.median(errors))))

    def slope(gs):
        return st.median((b[3] - a[3]) / (b[2] - a[2]) for a, b in itertools.combinations(gs, 2) if a[1] == b[1] and abs(a[2] - b[2]) >= .18)
    dates = sorted({g[0] for g in groups}, key=str)
    random.shuffle(dates)
    part = [slope([g for g in groups if g[0] not in set(dates[i::10])]) for i in range(10)]
    x = [g[2] for g in groups]
    y = [g[3] for g in groups]
    print(f"{sea}: groups {len(groups)}  beta by pairs {slope(groups):+.2f}, without a tenth of the dates {min(part):+.2f} to {max(part):+.2f}  rank correlation of error and gap {st.correlation(x, y, method='ranked'):+.2f}")
