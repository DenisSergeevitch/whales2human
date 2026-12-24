"""Second calculation, no shared code. Usage: check.py S02.csv S782M.csv S01.csv  (standard library)

Ratios inside single calls. Every clan and type has one vote. Closeness to 3:2, 2:1 and 3:1 falls off
smoothly (scale 4%). The comparison multiplies all ratios by one factor from 0.82 to 1.22.
"""
import csv
import math
import random
import sys
from collections import defaultdict

random.seed(2)
tables = (("Pacific", "clan_name", "coda_type", "date", "nclicks"), ("Other two seas", "dialectname", "codatype", "date", "nclicks"), ("Other two seas", "Clan", "CodaType", "Date", "nClicks"))
seas = defaultdict(list)
for path, (sea, clan, kind, day, count) in zip(sys.argv[1:4], tables):
    votes, dates = defaultdict(list), defaultdict(set)
    for r in csv.DictReader(open(path, encoding="utf-8-sig", errors="replace", newline="")):
        n = int(float(r[count]))
        if len(r[day]) < 6 or r[clan] in ("", "NA", "#N/A") or r[kind] in ("", "NA", "#N/A") or "NOISE" in r[kind] or r.get("codacontam", "clean") != "clean" or not 3 <= n <= 10:
            continue
        g = [float(r[f"ICI{i}"] or 0) for i in range(1, n)]
        if min(g) > 0:
            votes[r[clan], r[kind]].append([abs(math.log(b / a)) for a, b in zip(g, g[1:])])
            dates[r[clan], r[kind]].add(r[day].replace("-", "/"))
    for key, calls in votes.items():
        if len(calls) >= 20 and len(dates[key]) >= 3:
            v = [x for c in random.sample(calls, min(len(calls), 60)) for x in c if math.log(1.2) <= x <= math.log(3.5)]
            if len(v) >= 10:
                seas[sea].append(v)
for sea, sets in seas.items():
    def close(move):
        return sum(sum(max(math.exp(-((x + move - math.log(q)) / .04) ** 2 / 2) for q in (1.5, 2, 3)) for x in v) / len(v) for v in sets) / len(sets)

    now, other = close(0), [close(-.2 + .01 * i) for i in range(41)]
    print(f"{sea:15} clans and types {len(sets):3}  closeness {now:.3f}, other factors {sum(other) / 41:.3f}, as high at {sum(o >= now - 1e-12 for o in other)} of 41; best factor {math.exp(-.2 + .01 * other.index(max(other))):.2f}")
