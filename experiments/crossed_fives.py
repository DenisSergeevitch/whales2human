"""T-871. Swap the source of the reference calls while holding targets fixed."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import date, datetime
from decimal import Decimal
from fractions import Fraction as F
from itertools import combinations
from math import comb
from pathlib import Path
from statistics import mean

AREAS = ("DOM", "HEL", "BAL")
DOM = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
MED = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"


def calls(path, region):
    dom = region == "DOM"
    if hashlib.sha256(path.read_bytes()).hexdigest() != (DOM if dom else MED):
        raise ValueError("Use the pinned S01 and S782M releases")
    with path.open(encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            if dom:
                if not 1 <= int(r["codaNUM2018"]) <= 4930:
                    continue
                d = datetime.strptime(r["Date"], "%d/%m/%Y").date()
                n = int(r["nClicks"])
            else:
                if r["loc"] != region:
                    continue
                d = date(*(int(r[k]) for k in ("year", "month", "day")))
                n = int(r["nclicks"])
            if n in (5, 6):
                gaps = [Decimal(r[f"ICI{i}"] or 0)*10**9 for i in range(1, n)]
                assert all(int(x) == x for x in gaps)
                if min(gaps) > 0:
                    yield d, line, tuple(map(int, gaps))


def distance(x, y, raw):
    if raw:
        return sum(abs(a-b) for a, b in zip(x, y))
    s, t = sum(x), sum(y)
    return F(sum(abs(a*t-b*s) for a, b in zip(x, y)), s*t)


def ranked(g, bank, raw):
    rows = []
    for day, _, h in bank:
        l, r = distance(g[:4], h, raw), distance(g[1:], h, raw)
        rows.append((min(l, r), (l < r)-(l > r), day))
    return sorted(rows)


def win(rows, m, drop=None):
    """Count first-only minus last-only wins. All other subsets tie."""
    if drop is not None:
        rows = [row for row in rows if row[2] != drop]
    n = len(rows)
    surplus = i = 0
    while n-i >= m:
        j, first, last = i, 0, 0
        while j < n and rows[i][0] == rows[j][0]:
            first += rows[j][1] > 0
            last += rows[j][1] < 0
            j += 1
        # Subsets avoiding all better ranks and selecting exclusively
        # first (or last) at this distance. The no-selection terms cancel.
        surplus += comb(n-j+first, m)-comb(n-j+last, m)
        i = j
    return F(1, 2) + F(surplus, 2*comb(n, m))


def fixture():
    # Includes an exact tie and a shared distance on opposite sides.
    g = (1, 2, 3, 2, 1)
    bank = [(0, i, h) for i, h in enumerate(
        [(1, 2, 3, 2), (2, 3, 2, 1), (2, 2, 2, 2), (2, 1, 3, 2), (4, 4, 4, 4)])]
    for m in range(1, 6):
        scores = []
        for subset in combinations(bank, m):
            a, b = [min(distance(edge, h, False) for _, _, h in subset)
                    for edge in (g[:4], g[1:])]
            scores.append(F((a < b)+(a <= b), 2))
        assert win(ranked(g, bank, False), m) == mean(scores)


def rate(data, omit=None):
    by_day = defaultdict(list)
    for (d, _), value in data.items():
        if d.year != omit:
            by_day[d].append(value)
    return mean(mean(v) for v in by_day.values())


def percent(x):
    return round(float(100*x), 6)


def run(data, year=2005, raw=False):
    full = year == 2005 and not raw
    print("through", year, "raw", raw)
    banks, targets = {}, {}
    for name, rows in data.items():
        banks[name] = [r for r in rows if r[0].year <= year and len(r[2]) == 4]
        targets[name] = [r for r in rows if r[0].year > year and len(r[2]) == 5]
        print(name, "refs/dates, tests/dates, unused 5/6",
              *(x for group in (banks[name], targets[name])
                for x in (len(group), len({r[0] for r in group}))),
              len(rows)-len(banks[name])-len(targets[name]))
    support = defaultdict(dict)
    for source, bank in banks.items():
        sizes = Counter(r[0] for r in bank)
        assert len(bank) >= 10
        drops = [d for d in sorted(sizes) if len(bank)-sizes[d] >= 10] if full else []
        results = {}
        for area, tests in targets.items():
            scores = defaultdict(dict)
            for d, line, g in tests:
                ordered = ranked(g, bank, raw)
                scores[None][d, line] = win(ordered, 10)
                if full:
                    if area != "BAL" and source != "BAL":
                        far = sum(x > F(1, 10) for x, _, _ in ordered)
                        close = 1-F(comb(far, 10), comb(len(ordered), 10))
                        support[area, source][d, line] = (close, scores[None][d, line])
                    scores["one"][d, line] = win(ordered, 1)
                    for day in drops:
                        scores[day][d, line] = win(ordered, 10, day)
                    if "--details" in sys.argv:
                        print("case", area, source, d, line, float(scores[None][d, line]))
            results[area] = scores
            print("target/source", area, source, "ten", percent(rate(scores[None])),
                  "single", percent(rate(scores["one"])) if full else "-")
        a, b = results["DOM"], results["HEL"]
        years = sorted({d.year for row in (a, b) for d, _ in row[None]})
        for y in [None]+years:
            print("DOM minus HEL", source, "omit year", y,
                  percent(rate(a[None], y)-rate(b[None], y)))
        if full:
            print("drop reference day", source, len(drops), "skipped", len(sizes)-len(drops))
            for d in drops:
                print(d, percent(rate(a[d])-rate(b[d])))


    if full:
        for area in ("DOM", "HEL"):
            keep = [k for k in support[area, "DOM"]
                    if all(support[area, src][k][0] >= F(1, 2) for src in ("DOM", "HEL"))]
            print("shared coverage", area, len(keep), len({d for d, _ in keep}))
            for src in ("DOM", "HEL"):
                group = support[area, src]
                print(src, "close", percent(rate({k: x for k, (x, y) in group.items()})),
                      "restricted first", percent(rate({k: group[k][1] for k in keep})) if keep else None)


if __name__ == "__main__":
    fixture()
    archive = {a: list(calls(Path(sys.argv[1 if a == "DOM" else 2]), a)) for a in AREAS}
    run(archive)
    run(archive, raw=True)
    run(archive, year=2007)
