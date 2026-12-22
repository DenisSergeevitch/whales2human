"""T-805. Exact type-profile differences at fixed click counts."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from datetime import date
from functools import lru_cache
from math import comb
from pathlib import Path
from random import Random
from statistics import fmean, quantiles

SHA = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected S782M analysed table")
    rows, seen, lengths = [], set(), {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            if r["codanum"] in seen:
                raise ValueError("Duplicate coda number")
            seen.add(r["codanum"])
            n, typ = int(r["nclicks"]), int(r["codatype"])
            if any(float(r[f"ICI{k}"]) <= 0 for k in range(1, n)):
                print("excluded nonpositive interval at row", i)
                continue
            if lengths.setdefault(typ, n) != n:
                raise ValueError("Type spans lengths")
            day = date(int(r["year"]), int(r["month"]), int(r["day"]))
            position = (float(r["lat"]), float(r["long"]))
            rows.append((day, r["loc"], r["grpvar"], position, r["file"], i, typ))
    print("rows, usable, types, files", len(seen), len(rows), len(lengths), len({r[4] for r in rows}))
    return rows, lengths


@lru_cache(maxsize=None)
def expected(N, K, n, h, r):
    """Expected absolute profile difference from one type with K of N in its pool.

    Draw n calls from this pool. h and r are total sizes of the held file
    and remainder across all pools, respectively.
    """
    numerator = 0
    for x in range(max(0, n+K-N), min(n, K)+1):
        numerator += comb(K, x)*comb(N-K, n-x)*abs(x*r-(K-x)*h)
    return numerator/(comb(N, n)*h*r)


def evaluate(rows, lengths, spatial, out):
    groups, scores, count = defaultdict(list), [], Counter()
    for day, area, group, pos, name, line, label in rows:
        groups[day, area, group, pos if spatial else None].append((name, line, label))
    for (day, area, group, _), seq in groups.items():
        total = Counter(t for _, _, t in seq)
        size = Counter(lengths[t] for _, _, t in seq)
        kinds = Counter(lengths[t] for t in total)
        blocks = defaultdict(list)
        for name, line, t in seq:
            blocks[name].append((line, t))
        for part in blocks.values():
            h, r = len(part), len(seq)-len(part)
            if h < 3 or r < 5:
                count["too_small"] += 1
                continue
            held = Counter(t for _, t in part)
            held_size = Counter(lengths[t] for _, t in part)
            possible = any(kinds[j] >= 2 and 0 < held_size[j] < size[j] for j in size)
            obs = sum(abs(held[t]*r-(v-held[t])*h) for t, v in total.items())/(2*h*r)
            free = sum(expected(h+r, v, h, h, r) for v in total.values())/2
            fixed = sum(expected(size[lengths[t]], v, held_size[lengths[t]], h, r)
                        for t, v in total.items())/2
            i = min(line for line, t in part)
            out.writerow([int(spatial), day, area, group, i, h, r, int(possible), obs, free, fixed])
            count["informative" if possible else "no_exchange"] += 1
            scores.append((day, area, i, h, obs, free, fixed, possible))
    print("same position" if spatial else "main", "groups", len(groups), dict(count))
    return scores


def summarize(rows, name, details=False):
    if not rows:
        print(name, "no support")
        return
    visits = defaultdict(list)
    for day, area, i, h, a, b, c, valid in rows:
        visits[day, area].append((a, b, c))
    years = defaultdict(list)
    for (day, area), seq in sorted(visits.items()):
        years[day.year].append((day, *map(fmean, zip(*seq))))
    annual = []
    for year, seq in sorted(years.items()):
        day, a, b, c = zip(*seq)
        annual.append((fmean(a), fmean(b), fmean(c)))
        if details:
            print(year, "visits", len(seq), "held files", sum(v[0].year == year for v in rows),
                  *[round(x, 8) for x in annual[-1]])
    obs, free, fixed = map(fmean, zip(*annual))
    print(name, "files, held codas, dates, visits, years", len(rows), sum(v[3] for v in rows),
          len({v[0] for v in rows}), len(visits), len(years),
          "TV observed free fixed excess", obs, free, fixed, obs-fixed)
    if not details:
        return
    gains = [a-c for a, b, c in annual]
    omissions = [fmean(gains[:i]+gains[i+1:]) for i in range(len(gains))]
    print("years with excess, omit year min/max", sum(g > 0 for g in gains),
          min(omissions), max(omissions))
    by_day = {}
    for year, seq in years.items():
        grouped = defaultdict(list)
        for day, a, b, c in seq:
            grouped[day].append(a-c)
        by_day[year] = list(grouped.values())
    rng = Random(36805)
    for nested in [False, True]:
        boot = []
        for _ in range(9999):
            if nested:
                sample = rng.choices(list(by_day.values()), k=len(years))
                boot.append(fmean(fmean(x for d in rng.choices(days, k=len(days)) for x in d)
                                  for days in sample))
            else:
                boot.append(fmean(rng.choices(gains, k=len(gains))))
        q = quantiles(boot, n=40, method="inclusive")
        print("nested" if nested else "year", "bootstrap", q[0], q[-1])
    print("files above, tied, below", sum(a > c+1e-12 for *_, a, b, c, p in rows),
          sum(abs(a-c) <= 1e-12 for *_, a, b, c, p in rows),
          sum(a < c-1e-12 for *_, a, b, c, p in rows))
    ordered = sorted(rows, key=lambda v: v[4]-v[6])
    print("extremes", ordered[0], ordered[-1])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv", type=Path)
    p.add_argument("--details", type=Path, required=True)
    args = p.parse_args()
    rows, lengths = read(args.csv)
    with args.details.open("x", newline="") as f:
        out = csv.writer(f, delimiter="\t")
        out.writerow("spatial date area group row held rest informative TV free fixed".split())
        for spatial in [False, True]:
            scores = evaluate(rows, lengths, spatial, out)
            summarize(scores, "all")
            use = [r for r in scores if r[-1]]
            summarize(use, "informative", details=True)
            for loc in ("BAL", "HEL"):
                summarize([v for v in use if v[1] == loc], loc)


if __name__ == "__main__":
    main()
