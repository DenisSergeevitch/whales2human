"""Second reading of endings.py. Usage: endings_check.py S02.csv S782M.csv S01.csv  (standard library)

Ranks replace values, and each date gives the median over its groups instead of a mean.
"""
import csv
import statistics as st
import sys
from collections import defaultdict


def ranks(v):
    order, out = sorted(range(len(v)), key=v.__getitem__), [0.] * len(v)
    i = 0
    while i < len(v):
        j = i
        while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for k in range(i, j + 1):
            out[order[k]] = (i + j) / 2
        i = j + 1
    return out


def like(a, b):
    return st.correlation(ranks(a), ranks(b))


names = (("Pacific", "loc", "date", "clan_name", "coda_type", "nclicks"), ("Mediterranean", "loc", "date", "dialectname", "codatype", "nclicks"),
         ("Dominica", None, "Date", "Clan", "CodaType", "nClicks"))
for path, (sea, place, day, clan, kind, count) in zip(sys.argv[1:4], names):
    groups = defaultdict(list)
    for r in csv.DictReader(open(path, encoding="utf-8-sig", newline="")):
        n = int(float(r[count]))
        if len(r[day]) < 8 or not 5 <= n <= 10 or r.get("codacontam", "clean") != "clean" or "NOISE" in r[kind] or r[kind].endswith("i"):
            continue
        gaps = [float(r[f"ICI{k}"] or 0) for k in range(1, n)]
        if min(gaps) > 0:
            groups[(place and r[place], r[day].replace("-", "/")), r[clan], r[kind], n].append(gaps)
    dates, long = defaultdict(list), defaultdict(list)
    for (date, *_), rows in groups.items():
        mid = [st.median(c) for c in zip(*rows)]
        rows = [r for r in rows if all(abs(g / m - 1) <= .5 for g, m in zip(r, mid))]
        if len(rows) < 8:
            continue
        c = list(zip(*rows))
        m = [st.fmean(v) for v in c]
        if any(len(set(v)) == 1 for v in c):
            continue
        if m[-1] == max(m) and m[-1] > 1.3 * st.median(m[:-1]) and max(m[:3]) < 1.3 * min(m[:3]):
            dates[date].append((st.fmean(like(c[i], c[j]) for i in range(3) for j in range(i)), st.fmean(like(c[i], c[-1]) for i in range(3))))
        if len(m) >= 6 and max(m) < 1.3 * min(m):
            long[date].append(st.fmean(like(a, b) for a, b in zip(c, c[1:])) - st.fmean(like(a, b) for a, b in zip(c, c[2:])))
    if len(dates) >= 5:
        v = [[st.median(x) for x in zip(*g)] for g in dates.values()]
        print(f"{sea}: slow last gap, dates {len(v)}  opening {st.fmean(a for a, _ in v):.3f}  last {st.fmean(b for _, b in v):.3f}  lower on {sum(b < a for a, b in v)}")
    if len(long) >= 5:
        v = [st.median(g) for g in long.values()]
        print(f"{sea}: long even calls, dates {len(v)}  D by ranks {st.fmean(v):+.3f}")
