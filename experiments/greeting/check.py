"""Second calculation. Usage: check.py S02.csv S782M.csv [--typed]  (standard library)

First and last five calls against the calls between, by ranks of typicality inside the day.
Significance from sign flips over days.
"""
import csv
import random
import re
import statistics as st
import sys
from collections import Counter, defaultdict

random.seed(8)
names = (("Pacific", "date", "clan_name", "coda_type", "coda_number"), ("Mediterranean", "date", "dialectname", "codatype", "codanum"))
for path, (sea, day, clan, kind, number) in zip(sys.argv[1:3], names):
    days = defaultdict(list)
    for r in csv.DictReader(open(path, encoding="utf-8-sig", newline="")):
        if len(r[day]) > 4 and r.get("codacontam", "clean") == "clean" and (order := re.search(r"(\d+)(\.0)?$", r[number])) and (r[kind] not in ("", "NA", "#N/A") or "--typed" not in sys.argv):
            days[r["loc"], r[day]].append((int(order[1]), r[clan], r[kind], int(float(r["nclicks"]))))
    keep = {}
    for k, g in days.items():
        g.sort(key=lambda c: c[0])
        n = [c[3] for c in g]
        if len(n) >= 20:
            down = lambda v: sum(b < a for a, b in zip(v, v[1:]))
            if down(n) >= .5 * st.fmean(down(random.sample(n, len(n))) for _ in range(100)):
                keep[k] = g
    every = Counter((c[1], c[2]) for g in keep.values() for c in g)
    clans = Counter(c[1] for g in keep.values() for c in g)
    out = [[], []]
    for g in keep.values():
        own, many = Counter((c[1], c[2]) for c in g), Counter(c[1] for c in g)
        v = [(every[c[1], c[2]] - own[c[1], c[2]]) / max(clans[c[1]] - many[c[1]], 1) for c in g]
        rank = [(sum(b < a for b in v) + .5 * sum(b == a for b in v)) / len(v) for a in v]
        for part, ends in zip(out, (rank[:5], rank[-5:])):
            part.append(st.fmean(ends) - st.fmean(rank[5:-5]))
    for name, v in zip(("first five", "last five"), out):
        p = (1 + sum(abs(sum(x if random.random() < .5 else -x for x in v)) >= abs(sum(v)) for _ in range(4000))) / 4001
        print(f"{sea:14} {name:10} days {len(v)}  rank of typicality against the middle {st.fmean(v):+.3f}  p {p:.4f}")
