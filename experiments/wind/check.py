"""Second calculation, no shared code. Usage: check.py S02.csv S782M.csv S01.csv experiments/wind/wind.csv.gz

Ranks inside each expedition. The comparison turns the wind among the working days of the
expedition. Medians replace means. Standard library only.
"""
import csv
import datetime as dt
import gzip
import math
import random
import re
import statistics as st
import sys
from collections import Counter, defaultdict

random.seed(11)
wind = {(r["sea"], r["block"], r["date"]): float(r["wind_ms"]) for r in csv.DictReader(gzip.open(sys.argv[4], "rt")) if r["year_shift"] == "0"}
names = (("Pacific", "loc", "date", "%Y-%m-%d", "clan_name", "coda_type", "nclicks", "duration", "coda_number"),
         ("Mediterranean", "loc", "date", "%m/%d/%Y", "dialectname", "codatype", "nclicks", "duration", "codanum"),
         ("Dominica", None, "Date", "%d/%m/%Y", "Clan", "CodaType", "nClicks", "Duration", None))


def ranks(v):
    return [sum(b < a for b in v) + .5 * sum(b == a for b in v) - len(v) / 2 for a in v]


table = defaultdict(dict)  # measure -> (sea, expedition) -> list of (wind, value)
for path, (sea, place, day, form, clan, kind, count, length, number) in zip(sys.argv[1:4], names):
    calls, typical = defaultdict(list), defaultdict(list)
    for r in csv.DictReader(open(path, encoding="utf-8-sig", errors="replace", newline="")):
        if len(r[day]) < 6 or r.get("codacontam", "clean") != "clean" or not r[length] or float(r[length]) <= 0 or float(r[count]) < 2:
            continue
        date = dt.datetime.strptime(r[day].replace("-", "/") if sea == "Dominica" else r[day], form).date()
        n, serial = int(float(r[count])), re.search(r"(\d+)(\.0)?$", r[number]) if number else None
        calls[place and r[place] or "DOM", date].append((int(serial[1]) if serial else None, r[clan], r[kind], n, math.log(float(r[length]))))
        typical[r[clan]].append(math.log(n))
        typical[r[clan], n].append(math.log(float(r[length])))
    middle = {k: st.median(v) for k, v in typical.items()}
    mean = {k: st.fmean(v) for k, v in typical.items()}
    days = defaultdict(list)
    for (where, date), g in calls.items():
        usable = [c for c in g if 3 <= c[3] <= 10]
        if len(g) >= 5 and len(usable) >= 5:
            v = {"count": st.fmean(math.log(c[3]) - mean[c[1]] for c in g), "tempo": st.median(c[4] - middle[c[1], c[3]] for c in usable)}
            if number and len(g) >= 20:
                k = [c[2] for c in sorted(g, key=lambda c: c[0])]
                v["repeats"] = st.fmean(a == b for a, b in zip(k, k[1:])) - sum(m * (m - 1) for m in Counter(k).values()) / len(k) / (len(k) - 1)
            days[f"{where}{date.year}"].append((date, v))
    for block, g in days.items():
        if len(g) >= 3:
            g.sort(key=lambda q: q[0])
            for k in ("count", "tempo", "repeats"):
                pairs = [(wind[sea, block, str(date)], v[k]) for date, v in g if k in v]
                if len(pairs) >= 3:
                    table[k][sea, block] = pairs
for k, parts in table.items():
    for seas in (("Pacific",), ("Mediterranean", "Dominica")):
        use = [([p[0] for p in v], ranks([p[1] for p in v])) for (sea, _), v in parts.items() if sea in seas]

        def total(turn):
            top = size = 0
            for x, y in use:
                j = random.randrange(len(x)) if turn else 0
                a = ranks(x[j:] + x[:j])
                top += sum(p * q for p, q in zip(a, y)) / len(x)
                size += math.sqrt(sum(p * p for p in a) * sum(q * q for q in y)) / len(x)
            return top / size

        real, fake = total(False), [total(True) for _ in range(4000)]
        centre = st.fmean(fake)
        p = (1 + sum(abs(f - centre) >= abs(real - centre) for f in fake)) / 4001
        print(f"{' + '.join(seas):26} {k:8} expeditions {len(use):2} dates {sum(len(x) for x, _ in use):3}  rank link {real:+.3f}, turned {centre:+.3f}  p {p:.4f}")
