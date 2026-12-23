"""Independent #453 pulse audit from turn_path_check.py --reverse-pitch --cases."""
import argparse
import csv
from collections import defaultdict, namedtuple
from decimal import Decimal as D
from hashlib import sha256
from itertools import product
from pathlib import Path
from statistics import mean, median

RETAGS = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
CASES = "16f59aa230b968834b2efa9b4aa9d1841d78f6ede9515c011f9e1b09144f2e77"
LATE = {"sw091a", "sw097a", "sw100a", "sw103a", "sw115b"}
Case = namedtuple("Case", "line tag label G C")


def change(y, prediction):
    # Difference of squares on the six-decimal path rates.
    a, b = (D(1) + D(prediction)*scale for scale in (1, D(".9")))
    return (b.ln() - a.ln()) * (2*(D(y) + 1).ln() - a.ln() - b.ln())


def join(source, cases):
    for path, digest in ((source, RETAGS), (cases, CASES)):
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Wrong input: {path.name}")
    focal, other = defaultdict(list), {}
    with source.open(newline="", encoding="utf-8-sig") as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            pulses = [D(row[f"IPI{k}"] or "0") for k in range(1, 41)]
            pulses = [x for x in pulses if x.is_finite() and x > 0 and x != 65535]
            if row["Focal"] == "1.0" and pulses:
                focal[row["Tag"]].append(median(pulses))
            if row["Focal"] == "0.0":
                other[i, row["Tag"]] = median(pulses) if pulses else None
    reference = {tag: median(v) for tag, v in focal.items() if len(v) >= 10}
    with cases.open(newline="") as f:
        for r in csv.reader(f, delimiter="\t"):
            i, tag = int(r[0]), r[1]
            ipi, target = other[i, tag], reference.get(tag)
            label = "unknown" if None in (ipi, target) else (
                "far" if abs(ipi - target) > D(".10") else "near")
            g = change(r[5], r[6])
            yield Case(i, tag, label, g, g - change(r[9], r[10]))


def summary(name, rows):
    dates = defaultdict(list)
    for row in rows:
        dates[row.tag].append(row)
    g = {t: mean(r.G for r in v) for t, v in dates.items()}
    c = {t: mean(r.C for r in v) for t, v in dates.items()}
    n = len(dates)
    print(name, len(rows), n, "dates")
    for t, v in dates.items():
        counts = [sum(r.label == k for r in v) for k in ("near", "far", "unknown")]
        print(t, *counts, f"{g[t]:.10f}", f"{c[t]:.10f}", "omit",
              *(f"{(sum(x.values())-x[t])/(n-1):.10f}" for x in (g, c)))
    for tags in (set(dates), set(dates) & LATE):
        print("dates", len(tags), *(f"{mean(x[t] for t in tags):.10f}" for x in (g, c)))
    # Changing a subset's signs ties or beats the observed sum if its sum is <= 0.
    count = sum(sum(x for x, flip in zip(c.values(), bits) if flip) <= D("5e-13")
                for bits in product([0, 1], repeat=n))
    print("C tail", count, 2**n)
    return dates


def bound(dates, metric, restricted):
    # At a fixed retained size retain compulsory rows and the lowest optional scores.
    best = {0: (D(0), ())}
    for group in dates.values():
        forced, optional = [], []
        for r in group:
            score = getattr(r, metric)
            if restricted and r.label != "near":
                forced.append(score)
            else:
                optional.append((score, r.line))
        optional.sort()
        costs = []
        subtotal = sum(forced, D(0))
        for k in range(len(optional)+1):
            if k:
                subtotal += optional[k-1][0]
            if k or forced:
                costs.append((subtotal / (k+len(forced)), tuple(i for _, i in optional[k:])))
        stage = {}
        for size, (total, lines) in best.items():
            for daily, deleted in costs:
                kept = size + len(group) - len(deleted)
                candidate = total + daily
                if kept not in stage or candidate < stage[kept][0]:
                    stage[kept] = candidate, lines + deleted
        best = stage
    keys = sorted(best, reverse=True)
    k = next((n for n in keys if best[n][0] <= 0), None)
    crossed = k is not None
    if not crossed:
        k = min(keys, key=lambda n: best[n][0])
    value, ids = best[k]
    retained = [[getattr(r, metric) for r in v if r.line not in ids] for v in dates.values()]
    if abs(sum(mean(v) for v in retained)-value) > D("1e-22"):
        raise ValueError("Witness failed")
    print("near" if restricted else "all", metric, "cross" if crossed else "minimum",
          len(ids), f"{value/len(dates):.12f}", "lines", *sorted(ids))
    if k+1 in best:
        print("one fewer", len(ids)-1, f"{best[k+1][0]/len(dates):.12f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path)
    parser.add_argument("cases", type=Path)
    parser.add_argument("--rows", type=Path)
    args = parser.parse_args()
    rows = sorted(join(args.table, args.cases))
    if args.rows:
        with args.rows.open("w", newline="", encoding="utf-8") as f:
            for r in rows:
                print(r.line, r.tag, r.label, f"{r.G:.9f}", f"{r.C:.9f}", sep="\t", file=f)
    dates = summary("original", rows)
    summary("without near", [r for r in rows if r.label != "near"])
    summary("far only", [r for r in rows if r.label == "far"])
    for restricted in (True, False):
        for metric in ("G", "C"):
            bound(dates, metric, restricted)
