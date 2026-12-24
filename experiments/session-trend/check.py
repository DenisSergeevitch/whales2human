"""Second calculation. Usage: check.py S02.csv S782M.csv S01.csv  (standard library)

Last third of a day against the first third: difference of medians inside each group of place,
date, clan, type and click count, weighted by the smaller number of calls.
"""
import csv
import random
import re
import statistics as st
import sys
from collections import defaultdict
from math import exp, log

random.seed(5)
names = (("Pacific", "loc", "date", "clan_name", "coda_type", "nclicks", "duration", "coda_number"),
         ("Mediterranean", "loc", "date", "dialectname", "codatype", "nclicks", "duration", "codanum"),
         ("Dominica", None, "Date", "Clan", "CodaType", "nClicks", "Duration", "codaNUM2018"))
for path, (sea, place, day, clan, kind, count, length, number) in zip(sys.argv[1:4], names):
    days = defaultdict(list)
    for r in csv.DictReader(open(path, encoding="utf-8-sig", newline="")):
        n = int(float(r[count]))
        if len(r[day]) > 4 and (order := re.search(r"(\d+)(\.0)?$", r[number])) and r.get("codacontam", "clean") == "clean" and 2 <= n and r[length] and float(r[length]) > 0:
            days[place and r[place], r[day].replace("-", "/")].append((int(order[1]), (r[clan], r[kind], n), log(float(r[length]))))
    v = []
    for calls in days.values():
        calls.sort()
        groups = defaultdict(lambda: ([], []))
        for i, (_, key, y) in enumerate(calls):
            third = 3 * i // len(calls)
            if third != 1 and 3 <= key[2] <= 10 and "NOISE" not in key[1]:
                groups[key][third // 2].append(y)
        parts = [(min(len(a), len(b)), st.median(b) - st.median(a)) for a, b in groups.values() if min(len(a), len(b)) >= 3]
        if len(calls) >= 20 and parts:
            v.append(sum(w * d for w, d in parts) / sum(w for w, _ in parts))
    p = (1 + sum(abs(sum(x if random.random() < .5 else -x for x in v)) >= abs(sum(v)) - 1e-12 for _ in range(4000))) / 4001
    print(f"{sea:14} days {len(v):3}  last third against first {100 * (exp(st.fmean(v)) - 1):+.1f}%  p {p:.4f}  longer on {sum(x > 0 for x in v)}")
