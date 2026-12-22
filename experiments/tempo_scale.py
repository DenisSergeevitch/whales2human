"""Compare three tempo exponents on disjoint pairs."""
import argparse
import csv
import hashlib
import random
from collections import Counter, defaultdict
from datetime import date, datetime
from decimal import Decimal
from math import log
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
    label: str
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
            if n != 5:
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
            rows.append(Call(i, d.isoformat(), r.get("Clan", r.get("loc", "")),
                             r.get("CodaType", r.get("coda_type", "")), g))
    print(src, dict(counts), "kept", len(rows), "dates", len({r.day for r in rows}))
    return rows


def avg(rows):
    return tuple(map(fmean, zip(*rows)))


def fmt(v):
    return " ".join(f"{z:.8f}" for z in v)


def interval(gains):
    rng = random.Random(714)
    data = list(gains)
    n = len(data)
    draws = sorted(fmean(rng.choices(data, k=n)) for _ in range(10000))
    return fmt((fmean(data), draws[249], draws[9749]))


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--rows", action="store_true")
    return parser.parse_args()


def span(row):
    return sum(row.gaps[:2])


def pairs(rows, typed):
    buckets = defaultdict(list)
    stats = Counter()
    for r in rows:
        a, b, c, _ = r.gaps
        if typed and (not r.label or "NOISE" in r.label or r.label in {"#N/A", "unassigned"}):
            stats["no type"] += 1
            continue
        key = r.label if typed else 2*min(a, b) >= 3*c
        buckets[r.day, r.group, key].append(r)
    for group in buckets.values():
        ordered = sorted(group, key=lambda r: (span(r), r.line))
        stats["no mate"] += len(group) % 2
        for r, s in zip(ordered[:len(group)//2], reversed(ordered)):
            if 10*span(s) < 11*span(r):
                stats["ratio (pairs)"] += 1
            else:
                yield r, s
    print("excluded", dict(stats))


def report(src, rows, typed, details):
    print(src, "type" if typed else "split")
    groups = defaultdict(list)
    seen = set()
    wins = Counter()
    for a, b in pairs(rows, typed):
        if a.line in seen or b.line in seen:
            raise ValueError("repeated row")
        seen.update((a.line, b.line))
        change = log(span(b)/span(a))
        errors = []
        for k in ((3, 2) if typed else (3,)):
            truth = log(b.gaps[k]/a.gaps[k])
            errors.extend(abs(truth-e*change) for e in (1, 0, .5))
        groups[a.day].append(errors)
        wins[0 if abs(errors[0]-errors[1]) < 1e-12 else 1 if errors[0] < errors[1] else -1] += 1
        if details:
            print("pair", src, int(typed), a.line, b.line, fmt(errors))
    days = {d: avg(groups[d]) for d in sorted(groups)}
    print("pairs dates", len(seen)//2, len(days), "win tie loss", wins[1], wins[0], wins[-1])
    if not days:
        return
    print("loss", fmt(avg(days.values())))
    if details:
        for d, v in days.items():
            print("day", src, int(typed), d, len(groups[d]), fmt(v))
    gains = {d: v[1]-v[0] for d, v in days.items()}
    print("gain vs fixed and date limits", interval(gains.values()))
    print("gain vs partial and date limits", interval(v[2]-v[0] for v in days.values()))
    peak = max(days, key=lambda d: len(groups[d]))
    print("omit", peak, len(groups[peak]), fmt(avg(v for d, v in days.items() if d != peak)))
    if src == "S02":
        years = {d[:4] for d in days}
        omitted = [fmean(x for d, x in gains.items() if d[:4] != y) for y in years]
        print("year omissions", len(years), fmt((min(omitted), max(omitted))))


if __name__ == "__main__":
    args = arguments()
    print("last gap full, fixed, partial. For typed rows also third gap full, fixed, partial")
    for source in FILES:
        data = load(args.folder, source)
        if source != "S03":
            report(source, data, True, args.rows)
        report(source, data, False, args.rows)
