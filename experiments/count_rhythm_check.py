"""Second program for count_rhythm.py, standard library only: python -I count_rhythm_check.py pacific_coda_data.csv"""
import csv
import datetime
import math
import random
import statistics as st
import sys


def read(path):
    days, seen = {}, set()
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            n = int(r["nclicks"])
            if r["clan_name"] == "#N/A" or not 3 <= n <= 10:
                continue
            try:
                date = datetime.date.fromisoformat(r["date"])
            except ValueError:
                continue
            gaps = tuple(float(r[f"ICI{i}"]) for i in range(1, 31))
            gaps = tuple(g for g in gaps if g > 0)
            if len(gaps) == n - 1 and (r["clan_name"], date, gaps) not in seen:
                seen.add((r["clan_name"], date, gaps))
                days.setdefault(r["clan_name"], {}).setdefault(date, []).append(gaps)
    return days


def pairs(days, summary):
    """{clan: [(fives, sixes)]}, one pair per encounter."""
    out = {}
    for clan, by_date in days.items():
        groups, previous = [], None
        for date in sorted(by_date):
            if previous is None or (date - previous).days > 2:
                groups.append([])
            groups[-1].extend(by_date[date])
            previous = date
        found = []
        for g in groups:
            v = [[math.log(c[-1] * (n - 2) / sum(c[:-1])) for c in g if len(c) == n - 1] for n in (5, 6)]
            if min(map(len, v)) >= 10:
                found.append(tuple(map(summary, v)))
        if len(found) >= 3:
            out[clan] = found
    return out


def link(clans):
    xy = xx = yy = 0
    for x, y in clans:
        a, b = st.fmean(x), st.fmean(y)
        xy += sum((p - a) * (q - b) for p, q in zip(x, y))
        xx += sum((p - a) ** 2 for p in x)
        yy += sum((q - b) ** 2 for q in y)
    return xy / math.sqrt(xx * yy)


def ranks(x):
    return [sum(b < a for b in x) + (sum(b == a for b in x) - 1) / 2 for a in x]


def report(name, clans, rng, draws=5000):
    r = link(clans)
    hits = sum(abs(link([(x, rng.sample(y, len(y))) for x, y in clans])) >= abs(r) - 1e-12 for _ in range(draws))
    print(f"{name}: {sum(len(x) for x, _ in clans)} encounters, link {r:+.3f}, p {(1 + hits) / (draws + 1):.4f}")


days, rng = read(sys.argv[1]), random.Random(5)
for name, summary in (("means", st.fmean), ("medians", st.median),
                      ("share of codas with last gap over 1.25 times the others", lambda v: st.fmean(a > math.log(1.25) for a in v))):
    clans = [tuple(map(list, zip(*v))) for v in pairs(days, summary).values()]
    report(name, clans, rng)
    if name == "means":
        report("ranks inside clans", [(ranks(x), ranks(y)) for x, y in clans], rng)
