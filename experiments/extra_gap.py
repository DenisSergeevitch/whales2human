"""Align seven and eight clicks, keeping either end or dropping an interior gap."""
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
            if n not in (7, 8):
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
    rng = random.Random(712)
    data = list(gains)
    n = len(data)
    draws = sorted(fmean(rng.choices(data, k=n)) for _ in range(10000))
    return fmt((fmean(data), draws[249], draws[9749]))


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--rows", action="store_true")
    return parser.parse_args()


def loss(a, b):
    difference = [log(x/y) for x, y in zip(a, b)]
    center = median(difference)
    return fmean(abs(t-center) for t in difference)


def compare(a, b):
    closing, opening = loss(a, b[1:]), loss(a, b[:-1])
    interior = fmean(loss(a, b[:j]+b[j+1:]) for j in range(1, 6))
    check = loss(a[::-1], b[:0:-1]), loss(a[::-1], b[-2::-1])
    if max(abs(x-y) for x, y in zip(check, (closing, opening))) > 1e-12:
        raise ArithmeticError("Reversed alignment mismatch")
    return closing, opening, interior, loss(a[:-1], b[1:-1]), loss(a[:-1], b[:-2])


def report(src, rows, details):
    by_group = defaultdict(list)
    for r in rows:
        by_group[r.day, r.group, len(r.gaps)].append(r)
    groups, donors = defaultdict(list), set()
    wins = Counter()
    for r in rows:
        if len(r.gaps) != 6:
            continue
        others = by_group[r.day, r.group, 7]
        if not others:
            continue
        matches = []
        for z in others:
            donors.add(z.line)
            v = compare(r.gaps, z.gaps)
            matches.append(v)
            wins[0 if abs(v[0]-v[1]) < 1e-12 else 1 if v[0] < v[1] else -1] += 1
            if details:
                print("pair", src, r.line, z.line, fmt(v))
        groups[r.day].append(avg(matches))
    days = {d: avg(groups[d]) for d in sorted(groups)}
    print(src, "short/long available", sum(len(r.gaps) == 6 for r in rows),
          sum(len(r.gaps) == 7 for r in rows), "paired", sum(map(len, groups.values())),
          len(donors), "dates", len(days), "win tie loss", wins[1], wins[0], wins[-1])
    if not days:
        return
    print("loss", fmt(avg(days.values())))
    if details:
        for d, x in days.items():
            print("date", src, d, len(groups[d]), fmt(x))
    peak = max(days, key=lambda d: len(groups[d]))
    print("omit", peak, len(groups[peak]), fmt(avg(v for d, v in days.items() if d != peak)))
    gains = {d: v[1]-v[0] for d, v in days.items()}
    print("gain vs opening and date limits", interval(gains.values()))
    if src == "S02":
        years = {d[:4] for d in days}
        omissions = [fmean(v for d, v in gains.items() if d[:4] != y) for y in years]
        print("years omitted", len(years), fmt((min(omissions), max(omissions))))


if __name__ == "__main__":
    args = arguments()
    print("closing, opening, mean interior, shorter closing, shorter opening")
    for source in FILES:
        report(source, load(args.folder, source), args.rows)
