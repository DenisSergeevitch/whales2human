"""Second calculation. Usage: check.py S02.csv S782M.csv S01.csv

Shares no code with score.py. The moon's phase comes from Meeus's series with the main
orbital terms, blocks enter a regression as constants, and wrong phases come from moving
the dates of a block by a random number of days.
"""
import csv
import datetime
import math
import sys
from collections import defaultdict

import numpy as np

random = np.random.RandomState(4)


def light(day):
    """Illuminated fraction at noon UTC of a proleptic day number (Meeus, chapter 48)."""
    T = (day + 1721424.5 + .5 - 2451545.0) / 36525
    r = np.radians
    D = r(297.8501921 + 445267.1114034 * T)
    M = r(357.5291092 + 35999.0502909 * T)
    m = r(134.9633964 + 477198.8675055 * T)
    i = np.pi - D - r(6.289 * np.sin(m) - 2.1 * np.sin(M) + 1.274 * np.sin(2 * D - m) + .658 * np.sin(2 * D)
                      + .214 * np.sin(2 * m) + .11 * np.sin(D))
    return (1 + np.cos(i)) / 2


def rows(path, sea):
    with open(path, encoding="utf-8-sig", errors="replace", newline="") as handle:
        for r in csv.DictReader(handle):
            if sea == "Pacific":
                if len(r["date"]) < 10:
                    continue
                y, m, d = map(int, r["date"].split("-"))
                yield r["loc"], r["clan_name"], (y, m, d), r["nclicks"], r["duration"]
            elif sea == "Mediterranean":
                yield r["loc"], r["dialectname"], (int(r["year"]), int(r["month"]), int(r["day"])), r["nclicks"], r["duration"]
            else:
                d, m, y = map(int, r["Date"].replace("-", "/").split("/"))
                yield "DOM", r["Clan"], (y, m, d), r["nClicks"], r["Duration"]


def table(path, sea):
    calls = [(p, c, datetime.date(*d).toordinal(), d[0], int(float(n)), math.log(float(s)))
             for p, c, d, n, s in rows(path, sea) if s not in ("", "NA") and float(s) > 0 and float(n) >= 2]
    by_clan, by_kind = defaultdict(list), defaultdict(list)
    for _, c, _, _, n, s in calls:
        by_clan[c].append(math.log(n))
        if 3 <= n <= 10:
            by_kind[c, n].append(s)
    dates = defaultdict(lambda: ([], []))
    for p, c, day, year, n, s in calls:
        dates[p, year, day][1].append(math.log(n) - mean(by_clan, c))
        if 3 <= n <= 10:
            dates[p, year, day][0].append(s - mean(by_kind, (c, n)))
    good = {k: (np.mean(a), np.mean(b)) for k, (a, b) in dates.items() if len(a) >= 5}
    size = defaultdict(int)
    for p, year, _ in good:
        size[p, year] += 1
    return [(sea, p, year, day, *v) for (p, year, day), v in sorted(good.items()) if size[p, year] >= 3]


CACHE = {}


def mean(groups, key):
    if (id(groups), key) not in CACHE:
        CACHE[id(groups), key] = sum(groups[key]) / len(groups[key])
    return CACHE[id(groups), key]


def fit(x, y, dummies):
    """Correlation of what the block constants leave over."""
    rx, ry = (v - dummies @ np.linalg.lstsq(dummies, v, rcond=None)[0] for v in (x, y))
    return (rx.T @ ry) / np.sqrt((rx * rx).sum(0) * (ry @ ry))


data = {}
for path, sea in zip(sys.argv[1:4], ("Pacific", "Mediterranean", "Dominica")):
    CACHE.clear()
    data[sea] = table(path, sea)
for label, seas in (("Pacific", ["Pacific"]), ("Mediterranean", ["Mediterranean"]), ("Dominica", ["Dominica"]),
                    ("Mediterranean + Dominica", ["Mediterranean", "Dominica"])):
    r = [v for s in seas for v in data[s]]
    names = sorted({v[:3] for v in r})
    code = np.array([names.index(v[:3]) for v in r])
    dummies, day = np.eye(len(names))[code], np.array([v[3] for v in r], float)
    wrong = light(day[:, None] + random.uniform(0, 3652.5, (len(names), 5000))[code])
    for k, name in ((4, "tempo"), (5, "count")):
        y = np.array([v[k] for v in r])
        rho = fit(light(day)[:, None], y, dummies)[0]
        null = fit(wrong, y, dummies)
        print(f"{label:25} {name:5} dates {len(r):3} blocks {len(names):2}  r {rho:+.3f}  "
              f"p two-sided {(1 + np.sum(np.abs(null) >= abs(rho))) / 5001:.4f}  p higher {(1 + np.sum(null >= rho)) / 5001:.4f}")
