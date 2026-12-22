"""Second calculation for longer-faster-plan.md with other code, plus checks added after the score.

  python -I longer_faster_check.py DominicaCodas.csv pacific_coda_data.csv data_MedSpermWhales_RawCodas.csv
"""
import csv
import math
import random
import statistics as st
import sys
from collections import Counter, defaultdict

rng = random.Random(11)
SETUP = (("Clan", "Date", "nClicks"), ("clan_name", "date", "nclicks"), ("loc", "date", "nclicks"))


def read():
    rows = []
    for path, (group, date, count) in zip(sys.argv[1:4], SETUP):
        with open(path, encoding="utf-8-sig", errors="replace", newline="") as f:
            for r in csv.DictReader(f):
                n, gaps, i = int(r[count]), [], 1
                while r.get(f"ICI{i}") not in (None, "", "NA", "#N/A"):
                    gaps.append(float(r[f"ICI{i}"]))
                    i += 1
                gaps = [g for g in gaps if g > 0]
                if r[group] not in ("#N/A", "NA", "") and 3 <= n <= 10 and len(gaps) == n - 1 and r[date].replace("-", "/").count("/") == 2:
                    day = "/".join(p.lstrip("0") for p in r[date].replace("-", "/").split("/"))  # one spelling per date
                    rows.append((r[group], day, n, sum(gaps) / len(gaps), r.get("socunit", "")))
    return rows


def day_slopes(rows, key):
    days = defaultdict(list)
    for r in rows:
        if key(r):
            days[key(r), r[1]].append(r)
    out = defaultdict(list)
    for (name, _), v in days.items():
        if len(v) >= 20 and len(v) - max(Counter(r[2] for r in v).values()) >= 5:
            out[name].append(st.linear_regression([math.log(r[2] - 1) for r in v], [math.log(r[3]) for r in v]).slope)
    return out


def flip(b, draws=4000):
    total = abs(sum(b))
    return (1 + sum(abs(sum(x if rng.random() < .5 else -x for x in b)) >= total - 1e-9 for _ in range(draws))) / (draws + 1)


rows = read()
groups = {k: v for k, v in day_slopes(rows, lambda r: r[0]).items() if len(v) >= 8}
print("group: dates, mean slope, p | median slope | mean without its largest and smallest date")
for k, v in sorted(groups.items()):
    s = sorted(v)
    print(f"  {k:5s} {len(v):3d} {st.fmean(v):+.3f} {flip(v):.4f} | {st.median(v):+.3f} | {st.fmean(s[1:-1]):+.3f}")


def spread(parts):
    grand = st.fmean([x for p in parts for x in p])
    between = sum(len(p) * (st.fmean(p) - grand) ** 2 for p in parts)
    return between / sum((x - st.fmean(p)) ** 2 for p in parts for x in p)


sizes, pool = [len(v) for v in groups.values()], [x for v in groups.values() for x in v]
real, hits = spread(list(groups.values())), 0
for _ in range(2000):
    rng.shuffle(pool)
    parts, i = [], 0
    for n in sizes:
        parts.append(pool[i:i + n])
        i += n
    hits += spread(parts) >= real
print(f"do the groups differ at all? dates dealt out at random differ as much in {hits}/2000")

print("median gap in ms by click count (codas), groups with at least 20")
for k in sorted(groups):
    cells = []
    for n in range(3, 11):
        v = [r[3] for r in rows if r[0] == k and r[2] == n]
        cells.append(f"{n}: {1000 * st.median(v):.0f} ({len(v)})" if len(v) >= 20 else f"{n}: -")
    print(f"  {k:5s} " + ", ".join(cells))

print("Hellenic units, dates and mean slope")
units = day_slopes([r for r in rows if r[0] == "HEL"], lambda r: r[4])
print("  " + ", ".join(f"{k} {len(v)}: {st.fmean(v):+.2f}" for k, v in sorted(units.items(), key=lambda q: -len(q[1]))))
means = [st.fmean(v) for v in units.values()]
print(f"  units weighted equally {st.fmean(means):+.3f}, {sum(m > 0 for m in means)}/{len(means)} above zero, p {flip(means):.3f}")
for skip in units:
    v = [x for k, u in units.items() if k != skip for x in u]
    print(f"  without {skip}: {st.fmean(v):+.3f}, p {flip(v):.4f}")
