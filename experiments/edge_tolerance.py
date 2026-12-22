"""T-869. Enclose the edge choices in #859 under bounded timing shifts."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import date, datetime
from decimal import Decimal
from fractions import Fraction
from functools import lru_cache
from itertools import product
from pathlib import Path
from statistics import mean

DOM = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
MED = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
SCALE = 10**15
EPS = SCALE // 10**12
MASKS = [tuple(i for i in range(4) if m >> i & 1) for m in range(1, 15)]


def cases(path, area):
    dom = area == "DOM"
    if hashlib.sha256(path.read_bytes()).hexdigest() != (DOM if dom else MED):
        raise ValueError("Use pinned S01 and S782M")
    groups = defaultdict(lambda: defaultdict(list))
    counts = Counter()
    with path.open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            if dom:
                if not 1 <= int(r["codaNUM2018"]) <= 4930:
                    continue
                d = datetime.strptime(r["Date"], "%d/%m/%Y").date()
                key, n = r["Unit"], int(r["nClicks"])
            else:
                if r["loc"] != area:
                    continue
                d = date(*(int(r[k]) for k in ("year", "month", "day")))
                key, n = area, int(r["nclicks"])
            if n not in (5, 6):
                counts["other"] += 1
                continue
            g = tuple(Decimal(r[f"ICI{k}"] or 0)*10**9 for k in range(1, n))
            assert all(int(x) == x for x in g)
            if min(g) <= 0:
                counts["invalid"] += 1
                continue
            counts[n] += 1
            groups[key, d][n].append((i, tuple(map(int, g))))
    prior = {}
    for (key, d), rows in sorted(groups.items()):
        for i, g in rows[6]:
            if key not in prior:
                counts["no bank"] += 1
            else:
                past, bank = prior[key]
                yield d, past, i, g, bank
        if rows[5]:
            prior[key] = d, [h for _, h in rows[5]]
    print(area, counts)


def moved(g, delta):
    return tuple(x+b-a for x, a, b in zip(g, delta, delta[1:]))


@lru_cache(None)
def bounds(g, e):
    # Positive duration. Extremes of a ratio of affine forms occur at corners.
    lo, hi = [SCALE]*14, [0]*14
    for signs in product((-e, e), repeat=5):
        h = moved(g, signs)
        total = sum(h)
        for j, mask in enumerate(MASKS):
            part = sum(h[i] for i in mask)*SCALE
            lo[j] = min(lo[j], part//total)
            hi[j] = max(hi[j], (part+total-1)//total)
    return lo, hi


def nearest(x, refs, e):
    # L1 is twice the largest excess mass over a subset of gap indices.
    low, high = bounds(x, e)
    lower = upper = 2*SCALE
    for h in refs:
        a, b = bounds(h, e)
        lower = min(lower, 2*max(p-q for p, q in zip(low, b)))
        upper = min(upper, 2*max(p-q for p, q in zip(high, a)))
    return max(0, lower), upper


def classify(g, refs, e):
    if min(g) <= 2*e or any(min(h) <= 2*e for h in refs):
        return "?"
    a, b = nearest(g[:4], refs, e)
    c, d = nearest(g[1:], refs, e)
    return "F" if b+EPS < c else "L" if d+EPS < a else "?"


def plain(g, refs):
    # Direct L1, no subset bounds. Exact integers in nanoseconds.
    def distance(x):
        sx = sum(x)
        return min(Fraction(sum(abs(a*sum(h)-b*sx) for a,b in zip(x,h)), sx*sum(h))
                   for h in refs)
    delta = distance(g[1:])-distance(g[:4])
    if abs(delta) <= Fraction(1, 10**12):
        return "?"
    return "F" if delta > 0 else "L"


def witness(g, refs, original):
    for signs in product((-1, 1), repeat=6):
        alt = moved(g, tuple(i*500000 for i in signs))
        if min(alt) > 0 and plain(alt, refs) not in ("?", original):
            return "".join("+" if x == 1 else "-" for x in signs)
    return "."


def scores(rows):
    days = defaultdict(list)
    for d, past, line, choice, rev in rows:
        days[d].append((choice=="F", choice!="L", rev=="F", rev!="L"))
    rates = [tuple(map(mean, zip(*v))) for v in days.values()]
    return tuple(round(100*mean(v), 5) for v in zip(*rates))


def report(area, path):
    sample = list(cases(path, area))
    print("targets, dates", len(sample), len({r[0] for r in sample}))
    nominal = {}
    for e in [0, 100000, 500000, 1000000, 2500000]:
        rows = []
        flips = 0
        for d, past, line, g, refs in sample:
            backwards = [h[::-1] for h in refs]
            if e == 0:
                f, r = plain(g, refs), plain(g, backwards)
                assert "?" not in (f, r)
                nominal[line] = f, r
            else:
                f, r = classify(g, refs, e), classify(g, backwards, e)
                assert all(a in ("?", b) for a, b in zip((f,r), nominal[line]))
            rows.append((d, past, line, f, r))
            if e == 500000:
                corner = witness(g, refs, nominal[line][0]) if f == "?" else "."
                flips += corner != "."
                if "--details" in sys.argv:
                    print("case", area, d, past, line, *nominal[line], f, r, corner)
        print(area, "us", e//1000, Counter(v[3] for v in rows),
              Counter(v[4] for v in rows), scores(rows))
        if e == 500000:
            print("target-only flips", flips)
            for year in sorted({d.year for row in rows for d in row[:2]}):
                keep = [row for row in rows if year not in (row[0].year, row[1].year)]
                print(area, "omit", year, len(keep), scores(keep))
        bounds.cache_clear()


if __name__ == "__main__":
    report("DOM", Path(sys.argv[1]))
    for name in ("HEL","BAL"):
        report(name, Path(sys.argv[2]))
