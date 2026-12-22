"""Test spacing, separation and rhythm of two edge triplets."""
import argparse
import csv
import hashlib
import random
from collections import Counter, defaultdict
from datetime import date, datetime
from decimal import Decimal
from math import log
from pathlib import Path
from statistics import median, fmean
from typing import NamedTuple

FILES = {"S01": "DominicaCodas.csv", "S02": "pacific_coda_data.csv",
         "S03": "codasp.galapagos.20260423.csv"}
MS = 1_000_000  # nanoseconds


class Call(NamedTuple):
    line: int
    day: str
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
            if not 8 <= n <= 10:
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
            rows.append(Call(i, d.isoformat(), g))
    print(src, dict(counts), "kept", len(rows), "dates", len({r.day for r in rows}))
    return rows


def avg(rows):
    return tuple(map(fmean, zip(*rows)))


def fmt(v):
    return " ".join(f"{z:.8f}" for z in v)


def interval(gains):
    rng = random.Random(812)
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


def score(g):
    def peak(j):
        return g[j-2] < g[j-1] > g[j]

    n = len(g)+1
    positions = tuple((peak(j)+peak(n-j))/2 for j in (3, 4, 2))
    ordinary = median(x for i, x in enumerate(g, 1) if i not in (3, n-3))
    separators = tuple(abs(log(x/g[-3])) for x in (g[2], ordinary, g[-4]))
    expected = g[1]/g[0], 1, g[0]/g[1], g[-3]/g[-4]
    shape = tuple(abs(log(x*g[-2]/g[-1])) for x in expected)
    return positions, separators, shape


def evaluate(src, rows, details):
    panels, lengths = defaultdict(lambda: defaultdict(list)), Counter()
    for r in rows:
        lengths[len(r.gaps)+1] += 1
        for i, v in enumerate(score(r.gaps), 1):
            panels[i][r.day].append(v)
            if details:
                print("row", src, i, r.line, fmt(v))
    print("lengths", dict(lengths))
    for i in (1, 2, 3):
        report(src, "H"+str(i), panels[i], details, i == 1)


if __name__ == "__main__":
    args = arguments()
    print("H1 peak proportions 3 4 2. H2 log losses paired median adjacent.")
    print("H3 log losses copied flat inverted local.")
    for source in FILES:
        evaluate(source, load(args.folder, source), args.rows)
