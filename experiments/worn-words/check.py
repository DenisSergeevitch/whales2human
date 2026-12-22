"""Second calculation, no shared code. Usage: check.py S02.csv S01.csv  (standard library)

Pairs of groups. After each group's typical speed is removed, does the group with the larger
share of a type have the shorter calls of it? 1/2 is chance. Below 1/2 means longer.
"""
import csv
import itertools
import math
import random
import statistics as st
import sys
from collections import Counter, defaultdict

random.seed(4)
setups = (("Pacific", "clan_name", "coda_type", "date", "duration", 10, 3), ("Dominica", "Unit", "CodaType", "Date", "Duration", 5, 2))
for path, (name, group, kind, day, length, calls, days) in zip(sys.argv[1:3], setups):
    rows, seen = defaultdict(list), defaultdict(Counter)
    for r in csv.DictReader(open(path, encoding="utf-8-sig", errors="replace", newline="")):
        if name == "Dominica" and (r["Clan"] != "EC1" or r["Unit"] in ("ZZZ", "") or "NOISE" in r["CodaType"]):
            continue
        if r[group] in ("", "NA", "#N/A") or r[kind] in ("", "NA", "#N/A") or len(r[day]) < 6 or float(r[length] or 0) <= 0:
            continue
        date = r[day].replace("-", "/")
        rows[r[kind], r[group]].append((date, math.log(float(r[length]))))
        seen[r[group], date][r[kind]] += 1
    cell = {k: st.median(y for _, y in v) for k, v in rows.items() if len(v) >= calls and len({d for d, _ in v}) >= days}
    many = Counter(k for k, _ in cell)
    cell = {k: v for k, v in cell.items() if many[k[0]] >= 3}
    groups, kinds = sorted({g for _, g in cell}), {k for k, _ in cell}
    share = {}
    for g in groups:
        table = [c for (h, _), c in seen.items() if h == g and sum(c.values()) >= 10]
        for k in kinds:
            share[k, g] = st.fmean(c[k] / sum(c.values()) for c in table) if table else 0
    # typical speed of a group: median over types of its length against the median of the type
    middle = {k: st.median(v for (q, _), v in cell.items() if q == k) for k in kinds}
    for _ in range(20):
        speed = {g: st.median(v - middle[k] for (k, h), v in cell.items() if h == g) for g in groups}
        middle = {k: st.median(v - speed[g] for (q, g), v in cell.items() if q == k) for k in kinds}
    pairs = [(k, g, h, (cell[k, g] - speed[g]) - (cell[k, h] - speed[h])) for k in kinds for g, h in itertools.combinations(groups, 2) if (k, g) in cell and (k, h) in cell]

    def agree(give):
        won = total = 0
        for k, g, h, longer in pairs:
            more = share[k, give[g]] - share[k, give[h]]
            if more and longer:
                won += more * longer < 0
                total += 1
        return won / total

    real = agree({g: g for g in groups})
    orders = list(itertools.permutations(groups)) if len(groups) <= 7 else [random.sample(groups, len(groups)) for _ in range(5000)]
    fake = [agree(dict(zip(groups, o))) for o in random.sample(orders, min(3000, len(orders)))]
    print(f"{name:9} groups {len(groups)}, types {len(kinds)}, cells {len(cell)}, pairs {len(pairs)}: the more common one is shorter in {100 * real:.0f}% (handed over {100 * st.fmean(fake):.0f}%)  p shorter {(1 + sum(f >= real for f in fake)) / (1 + len(fake)):.4f}  p longer {(1 + sum(f <= real for f in fake)) / (1 + len(fake)):.4f}")
