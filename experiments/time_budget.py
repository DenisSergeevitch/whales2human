"""Compare time allocation in five- and seven-click annotations."""
import argparse
import csv
import hashlib
import random
from collections import Counter, defaultdict
from datetime import date, datetime
from decimal import Decimal
from itertools import combinations, product
from math import log, sqrt
from pathlib import Path
from statistics import fmean
from typing import NamedTuple

FILES = {"S01": "DominicaCodas.csv", "S02": "pacific_coda_data.csv",
         "S03": "codasp.galapagos.20260423.csv"}
MS = 1_000_000  # nanoseconds


class Call(NamedTuple):
    line: int
    day: str
    group: str
    gaps: tuple


def load(folder, src):
    rel = src + "/" + FILES[src]
    path = folder / rel
    pins = Path(__file__).with_name("inputs.sha256").read_text().splitlines()
    if hashlib.sha256(path.read_bytes()).hexdigest() + "  " + rel not in pins:
        raise ValueError(f"Check version of {rel}")
    seen, counts, rows = defaultdict(list), Counter(), []
    with path.open(newline="", encoding="utf-8-sig") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            counts["raw"] += 1
            if src == "S01":
                d = datetime.strptime(r["Date"].replace("/", "-"), "%d-%m-%Y").date()
                if not 2005 <= d.year <= 2012:
                    counts["other years"] += 1
                    continue
                n = int(r["nClicks"])
            elif src == "S02":
                if len(r["date"]) != 10 or r["date"][:4] != r["year"]:
                    counts["date"] += 1
                    continue
                d = date.fromisoformat(r["date"])
                n = int(r["nclicks"])
            else:
                d = datetime.strptime(r["date"], "%Y%m%d").date()
                n = 1+max(int(k[3:]) for k, v in r.items() if k.startswith("ICI") and v and Decimal(v))
            if n not in (5, 7):
                counts["other lengths"] += 1
                continue
            g = tuple(int(Decimal(r[f"ICI{j}"] or 0)*10**9) for j in range(1, n))
            if min(g) < 15*MS:
                counts["short"] += 1
                continue
            history = seen[d, n]
            if any(all(abs(a-b) <= 2*MS for a, b in zip(g, h)) for h in history):
                counts["copy"] += 1
                continue
            history.append(g)
            rows.append(Call(i, d.isoformat(), r.get("Clan", r.get("loc", "")), g))
    print(src, dict(counts), "kept", len(rows), "dates", len({r.day for r in rows}))
    return rows


def avg(rows):
    return tuple(map(fmean, zip(*rows)))


def fmt(v):
    return " ".join(f"{z:.8f}" for z in v)


def interval(gains):
    rng = random.Random(811)
    data = list(gains)
    n = len(data)
    draws = sorted(fmean(rng.choices(data, k=n)) for _ in range(10000))
    return fmt((fmean(data), draws[249], draws[9749]))


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--rows", action="store_true")
    return parser.parse_args()

def report(src, key, groups, details, higher=False):
    by_day = {d: avg(v) for d, v in sorted(groups.items()) if v}
    if not by_day:
        print(src, key, "no support")
        return
    n = sum(len(rows) for rows in groups.values())
    print(src, key, n, len(by_day), fmt(avg(by_day.values())))
    if details:
        for day, v in by_day.items():
            print("date", src, key, day, len(groups[day]), fmt(v))
    if len(by_day) < 2:
        return
    peak = max(by_day, key=lambda d: len(groups[d]))
    print("drop", peak, len(groups[peak]), fmt(avg(v for d, v in by_day.items() if d != peak)))
    years = sorted({d[:4] for d in by_day})
    for j in range(1, len(next(iter(by_day.values())))):
        delta = {d: (v[0]-v[j])*(1 if higher else -1) for d, v in by_day.items()}
        print("gain", j, interval(delta.values()), "dates > = <",
              sum(t > 0 for t in delta.values()), sum(t == 0 for t in delta.values()),
              sum(t < 0 for t in delta.values()))
        if src == "S02" and len(years) > 1:
            runs = [[x for d, x in delta.items() if d[:4] != y] for y in years]
            scores = list(map(fmean, runs))
            print("omit years", len(years), "min dates", min(map(len, runs)),
                  fmt((min(scores), max(scores))))


def similar(a, b):
    x, y = sum(a.gaps[:2]), sum(b.gaps[:2])
    return 10*max(x, y) <= 11*min(x, y)


def evaluate(src, calls, details):
    buckets = defaultdict(list)
    for r in calls:
        a, b = r.gaps[:2]
        shape = "fall" if 10*b < 9*a else "rise" if 10*b > 11*a else "flat"
        buckets[r.day, r.group, shape, len(r.gaps)].append(r)
    scores, used = defaultdict(lambda: defaultdict(list)), defaultdict(set)

    def save(label, x, y, values):
        scores[label][x.day].append(values)
        used[label].update((x.line, y.line))
        if details:
            print("pair", src, label, x.line, y.line, fmt(values))

    for (day, site, shape, m), longer in list(buckets.items()):
        if m != 6:
            continue
        for r, s in product(buckets[day, site, shape, 4], longer):
            a, b = r.gaps[0], s.gaps[0]
            result = (1 if a > b else .5 if a == b else 0, .5)
            save("H1", r, s, result)
            scores[shape][day].append(result)
            if similar(r, s):
                ratio = sum(s.gaps[2:])/sum(r.gaps[2:])
                save("H2", r, s, tuple(abs(log(ratio/t)) for t in (sqrt(2), 1, 2)))
        for r, s in combinations(longer, 2):
            if not similar(r, s):
                continue
            x, y = sorted((r, s), key=lambda row: sum(row.gaps[2:5]))
            a, b = sum(x.gaps[2:5]), sum(y.gaps[2:5])
            if a == b:
                continue
            last = x.gaps[-1]
            pred = max(15*MS, last-(b-a)/4), last, last*b/a
            save("H3", x, y, tuple(abs(v-y.gaps[-1])/MS for v in pred))
    for label in ("H1", "H2", "H3"):
        print("distinct rows", label, len(used[label]))
        report(src, label, scores[label], details, label == "H1")
    if src == "S02":
        for shape in ("fall", "flat", "rise"):
            report(src, shape, scores[shape], details, True)


if __name__ == "__main__":
    args = arguments()
    print("H1 hits chance. H2 log losses partial fixed double. H3 ms losses reduce fixed scale.")
    for source in FILES:
        evaluate(source, load(args.folder, source), args.rows)
