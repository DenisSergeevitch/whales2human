"""Sensitivity of #453 to uncertain caller credits. See turn-credit-plan.md."""
import argparse
import csv
from collections import defaultdict
from decimal import Decimal
from hashlib import sha256
from itertools import product
from math import fsum, log1p
from pathlib import Path
from random import Random
from statistics import median

TABLE = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
CASES = "16f59aa230b968834b2efa9b4aa9d1841d78f6ede9515c011f9e1b09144f2e77"
LATER = {"sw091a", "sw097a", "sw100a", "sw103a", "sw115b"}


def gain(y, prediction):
    y, p = log1p(float(y)), float(prediction)
    return (y - log1p(p))**2 - (y - log1p(.9*p))**2


def credits(table, cases):
    for path, expected in ((table, TABLE), (cases, CASES)):
        if sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Check input version or corrected export: {path.name}")
    marks, refs = {}, defaultdict(list)
    with table.open(encoding="utf-8-sig", newline="") as f:
        for line, row in enumerate(csv.DictReader(f), 2):
            tag = row["Tag"]
            values = [Decimal(row[f"IPI{i}"] or "0") for i in range(1, 41)]
            usable = [x for x in values if x.is_finite() and x > 0 and x != 65535]
            value = median(usable) if usable else None
            marks[line] = tag, row["Focal"], value
            if value is not None and row["Focal"] == "1.0":
                refs[tag].append(value)
    centers = {t: median(xs) for t, xs in refs.items() if len(xs) >= 10}
    for row in csv.reader(cases.read_text().splitlines(), delimiter="\t"):
        line = int(row[0])
        tag, role, value = marks[line]
        if role != "0.0" or row[1] != tag:
            raise ValueError(f"Wrong call at S19A line {line}")
        group = "unknown"
        if tag in centers and value is not None:
            group = "near" if abs(value-centers[tag]) <= Decimal(".10") else "far"
        g = gain(*row[5:7])
        yield line, tag, group, g, g-gain(*row[9:11])


def mean(xs):
    return fsum(xs)/len(xs)


def report(name, panel):
    daily = {}
    for tag, rows in sorted(panel.items()):
        if rows:
            daily[tag] = [mean([r[j] for r in rows]) for j in (3, 4)]
    print(name, sum(map(len, panel.values())), "cases on", len(daily), "dates")
    g, c = zip(*daily.values())
    flips = product((-1, 1), repeat=len(c))
    tail = sum(fsum(s*x for s, x in zip(sign, c)) >= fsum(c)-1e-12 for sign in flips)
    print("G, C, later G, C tail", f"{mean(g):+.9f}", f"{mean(c):+.9f}",
          f"{mean([v[0] for t, v in daily.items() if t in LATER]):+.9f}",
          f"{tail}/{2**len(c)}")
    print("date n near far unknown G C omit-G omit-C")
    for tag, (a, b) in daily.items():
        rows = panel[tag]
        counts = [sum(r[2] == k for r in rows) for k in ("near", "far", "unknown")]
        omit = [(fsum(col)-v)/(len(col)-1) for col, v in ((g, a), (c, b))]
        print(tag, len(rows), *counts, *(f"{v:+.9f}" for v in (a, b, *omit)))
    return mean(g)


def bound(panel, column, near_only):
    """Minimize the sum of retained date means at each exact deletion count."""
    best = {0: (0., ())}
    for _, rows in sorted(panel.items()):
        ranked = sorted((r for r in rows if not near_only or r[2] == "near"),
                        key=lambda r: (-r[column], r[0]))
        total = fsum(r[column] for r in rows)
        updated = {}
        for k in range(min(len(ranked)+1, len(rows))):
            removed = ranked[:k]
            score = (total-fsum(r[column] for r in removed))/(len(rows)-k)
            for prior, (value, ids) in best.items():
                n = prior+k
                if n not in updated or value+score < updated[n][0]:
                    updated[n] = value+score, ids+tuple(r[0] for r in removed)
        best = updated
    first = next((k for k in sorted(best) if best[k][0] <= 0), None)
    if first is None:
        print("no crossing, minimum", min(v[0] for v in best.values())/len(panel))
        return
    value, witness = best[first]
    deleted = set(witness)
    replay = mean([mean([r[column] for r in rows if r[0] not in deleted])
                   for rows in panel.values()])
    if len(deleted) != first or abs(replay-value/len(panel)) > 1e-12 or replay > 0:
        raise ValueError("Invalid deletion witness")
    print("minimum deletions", first, "previous and crossing means",
          *(f"{best[k][0]/len(panel):+.12f}" for k in (first-1, first)),
          "lines", *sorted(deleted))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retag", type=Path)
    parser.add_argument("cases", type=Path)
    parser.add_argument("--rows", type=Path)
    args = parser.parse_args()
    all_rows = list(credits(args.retag, args.cases))
    if args.rows:
        with args.rows.open("w", newline="") as out:
            for line, tag, group, g, c in all_rows:
                print(line, tag, group, f"{g:.9f}", f"{c:.9f}", sep="\t", file=out)
    panel = defaultdict(list)
    for row in all_rows:
        panel[row[1]].append(row)
    kept = {t: [r for r in rs if r[2] != "near"] for t, rs in panel.items()}
    far = {t: [r for r in rs if r[2] == "far"] for t, rs in panel.items()}
    report("original", panel)
    observed = report("excluding near", kept)
    report("far only", far)
    if not all(kept.values()) or sum(map(len, kept.values())) < 100:
        raise ValueError("Inconclusive under the plan")
    rng = Random(453)
    blocks = [([r[3] for r in panel[t]], len(kept[t])) for t in sorted(panel)]
    draws = [mean([mean(rng.sample(xs, n)) for xs, n in blocks]) for _ in range(10000)]
    print("random retained G median", f"{median(draws):+.9f}",
          "at or below observed", sum(x <= observed+1e-12 for x in draws), "/", len(draws))
    for j, metric in enumerate(("G", "C"), 3):
        for restricted in (True, False):
            print(metric, "near" if restricted else "any", end=" ")
            bound(panel, j, restricted)


if __name__ == "__main__":
    main()
