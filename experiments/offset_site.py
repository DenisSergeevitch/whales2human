"""Locate one shifted interior mark using three candidate scores."""
import argparse
import csv
import hashlib
import random
from collections import Counter, defaultdict
from datetime import date, datetime
from decimal import Decimal
from itertools import product
from pathlib import Path
from statistics import fmean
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
            if n != 7:
                counts["other lengths"] += 1
                continue
            g = tuple(int(Decimal(r[f"ICI{j}"] or 0)*10**9) for j in range(1, n))
            if min(g) < 20*MS:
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
    rng = random.Random(711)
    data = list(gains)
    n = len(data)
    draws = sorted(fmean(rng.choices(data, k=n)) for _ in range(10000))
    return fmt((fmean(data), draws[249], draws[9749]))


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--rows", action="store_true")
    return parser.parse_args()


def measures(g, j):
    a, b, c, d = g[j-2:j+2]
    return abs(3*(b-c)-(a-d)), abs(b-c), abs(b-c)/(b+c)


def trial(g, j, delta):
    shifted = list(g)
    shifted[j-1] += delta
    shifted[j] -= delta
    true, decoy = measures(shifted, j), measures(shifted, 6-j)
    return tuple(1 if x > y else .5 if x == y else 0 for x, y in zip(true, decoy))


def report(src, rows, size, details):
    groups, totals = defaultdict(list), [Counter() for _ in range(3)]
    for r in rows:
        scores = []
        for j, sign in product((2, 4), (-1, 1)):
            result = trial(r.gaps, j, sign*size*MS)
            if details:
                print("edit", src, r.line, j+1, sign*size, *result)
            for count, value in zip(totals, result):
                count[value] += 1
            scores.append(result)
        groups[r.day].append(avg(scores))
    days = {d: avg(groups[d]) for d in sorted(groups)}
    print(src, size, "ms", fmt(avg(days.values())))
    if size != 8:
        return
    print("wins/ties/misses", *[(t[1], t[.5], t[0]) for t in totals])
    if details:
        for d, score in days.items():
            print("day", src, d, len(groups[d]), fmt(score))
    peak = max(days, key=lambda d: len(groups[d]))
    print("omit", peak, len(groups[peak]), fmt(avg(v for d, v in days.items() if d != peak)))
    gains = {d: v[0]-v[1] for d, v in days.items()}
    print("gain vs raw, date limits", interval(gains.values()))
    print("gain vs fractional, date limits", interval(v[0]-v[2] for v in days.values()))
    if src == "S02":
        years = {d[:4] for d in days}
        omitted = [fmean(x for d, x in gains.items() if d[:4] != y) for y in years]
        print("year omissions", len(years), fmt((min(omitted), max(omitted))))


if __name__ == "__main__":
    args = arguments()
    print("linear residual, raw asymmetry, fractional asymmetry")
    for source in FILES:
        data = load(args.folder, source)
        for offset in (8, 4, 16):
            report(source, data, offset, args.rows)
