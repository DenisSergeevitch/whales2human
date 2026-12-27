"""Recount #2649 from S19A and check switch_distribution.py --details on stdin."""
import argparse
import csv
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import groupby, pairwise
from math import fsum
from pathlib import Path
from random import Random
from typing import NamedTuple

STOP = dict(sw061b=26800, sw078a=35570, sw085a=34230, sw090b=32455,
            sw106a=30625, sw106b=32145, sw114b=23360, sw119a=33440, sw119b=31590)
TIE = Fraction(1, 100)


class Call(NamedTuple):
    time: Fraction
    line: int
    who: str
    duration: Fraction


def records(path, digest):
    body = path.read_bytes()
    if sha256(body).hexdigest() != digest:
        raise ValueError(f"Wrong release: {path.name}")
    return csv.DictReader(body.decode("utf-8-sig").splitlines())


def series(root):
    key = records(Path(__file__).parent / "galapagos-ocean/extensions/dominica/deployments.csv",
                  "17cb8518603603691ff54dde4b3505e41c79c8f2ef67a47d6b1da7baaf3b6304")
    dates = {r["tag"]: r["date"] for r in key}
    annotations = records(root / "S19A/dswp-2014-2016-retagged-maor-2025.csv",
                          "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    groups = defaultdict(list)
    for line, row in enumerate(annotations, 2):
        tag, role = row["Tag"], row["Whale"].strip()
        start, duration = Fraction(row["TsTo"]), Fraction(row["Duration"])
        if duration <= TIE or Fraction(row["nClicks"]) < 2:
            raise ValueError(f"Check duration or clicks on line {line}")
        if not role or row["Focal"] not in ("0.0", "1.0") or (tag in STOP and start >= STOP[tag]):
            continue
        groups[dates[tag], tag, row["REC"]].append(Call(start, line, role, duration))

    for (day, tag, _), marks in sorted(groups.items()):
        seq = sorted(marks)
        tied = {c.line for a, b in pairwise(seq) if b.time - a.time <= TIE for c in (a, b)}
        # Join consecutive qualifying four-call windows.
        run = []
        for j in range(3, len(seq)):
            w = seq[j - 3:j + 1]
            if all(c.line not in tied for c in w) and all(
                    a.duration <= b.time - a.time <= 10 for a, b in pairwise(w)):
                run.extend([w[-1]] if run else w)
            elif run:
                yield day, tag, run
                run = []
        if run:
            yield day, tag, run


def block(run):
    edges, pairs = [], []
    for a, b in pairwise(run):
        if a.who == b.who:
            continue  # A common offset leaves a repeat gap unchanged.
        step = b.time - a.time
        gap = step - a.duration
        edges.extend([(a.who, b.who, 10 - step), (b.who, a.who, gap)])
        pairs.append((a.who, b.who, float(gap), float(10 - a.duration)))
    labels = sorted({c.who for c in run})

    def distances(arcs):
        # Tightest paths from the two fixed labels bound the offsets.
        d = {run[0].who: 0, run[-1].who: 0}
        for _ in labels:
            for a, b, cost in arcs:
                if a in d and (b not in d or d[b] > d[a] + cost):
                    d[b] = d[a] + cost
        return d

    upper = distances(edges)
    lower = distances([(b, a, cost) for a, b, cost in edges])
    box = [(r, -float(lower[r]), float(upper[r])) for r in labels]
    return box, pairs, fsum(gap for _, _, gap, _ in pairs)


def draw(blocks, rng):
    values = []
    for box, pairs, span in blocks:
        for _ in range(100000):
            offsets = {r: rng.uniform(lo, hi) if rng is not None and lo < hi else 0
                       for r, lo, hi in box}
            trial = [gap + (offsets[b] - offsets[a]) for a, b, gap, _ in pairs]
            if any(t < 0 or t > p[3] for t, p in zip(trial, pairs, strict=True)):
                continue
            if abs(fsum(trial) - span) > 1e-9:
                raise ArithmeticError("Total time in switch pauses changed")
            values.extend(trial)
            break
        else:
            raise ArithmeticError("No feasible shift")
    return values


def maxima(rows):
    """Sweep tied jumps together. Between its jumps a table's residual only falls."""
    n = len(rows)
    events = sorted((x, i) for i, row in enumerate(rows) for x in row)
    counts, peaks = [0] * n, [0] * n
    total = 0
    for _, group in groupby(events, key=lambda event: event[0]):
        indices = [i for _, i in group]
        for i in indices:
            peaks[i] = max(peaks[i], total - n * counts[i])
        total += len(indices)
        for i in indices:
            counts[i] += 1
        for i in indices:
            peaks[i] = max(peaks[i], n * counts[i] - total)
    return peaks


def check(label, columns, tables, report):
    rows = [[row[i] for i in columns] for row in tables]
    n = len(rows)
    short = [sum(x < 2.5 for x in row) for row in rows]
    deficit = sum(short) - n * short[0]
    peaks = maxima(rows)
    hits = sum(x >= deficit for x in peaks[1:])
    fixed = sum(x <= short[0] for x in short[1:])
    summary = (f"{label} switches {len(columns)} short {short[0]} mean {sum(short) / n} "
               f"deficit {deficit / n} fixed hits {fixed} scan hits {hits} tail {(1 + hits) / n}")
    if summary not in report:
        raise ValueError(f"Expected {summary}")
    if not label.startswith("omit-"):
        detail = [line.split() for line in report if line.startswith(f"table {label} ")]
        for j, (record, count, peak) in enumerate(zip(detail, short, peaks, strict=True)):
            if record[2:5] != [str(j), str(count), str(peak / n)]:
                raise ValueError(f"Count or maximum differs in {label} table {j}")
    if label == "whole":
        # The exploratory cutoff was selected after the primary scan.
        quick = [sum(x <= 0.5268062 for x in row) for row in rows]
        split = f"through 0.5268062 {quick[0]} vs {sum(quick) / n} "
        if not any(line.startswith("whole peak ") and split in line for line in report):
            raise ValueError(f"Expected {split}")
    print(summary)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    report = sys.stdin.read().splitlines()
    if not any(line.startswith("table ") for line in report):
        raise ValueError("Pipe the --details output into this check")

    starts = defaultdict(Counter)
    blocks, switches = [], []
    for day, tag, run in series(args.root):
        starts[day][tag] += len(run) - 3
        blocks.append(block(run))
        switches.extend((day, tag, j >= 3) for j, (a, b) in enumerate(pairwise(run), 1)
                        if a.who != b.who)
    chosen = {d: max(tags, key=lambda t: (tags[t], t)) for d, tags in starts.items()}
    whole = [i for i, (d, t, _) in enumerate(switches) if chosen[d] == t]
    scored = [i for i, (_, _, late) in enumerate(switches) if late]
    single = [i for i in whole if switches[i][2]]
    early = [i for i in whole if not switches[i][2]]
    targets = sum(tags.total() for tags in starts.values())
    if (len(blocks), targets, len(scored), len(starts)) != (291, 1049, 415, 14):
        raise ValueError("Unexpected sample")

    tables = [draw(blocks, None)] + [draw(blocks, Random(20261222 + i)) for i in range(999)]
    # Include even eligible tags with no switches when varying the tag choice.
    deficits = {d: dict.fromkeys(tags, 0) for d, tags in starts.items()}
    for i in scored:
        day, tag, _ = switches[i]
        deficits[day][tag] += sum(t[i] < 2.5 for t in tables) - len(tables) * (tables[0][i] < 2.5)
    lo, hi = (sum(f(v.values()) for v in deficits.values()) / len(tables) for f in (min, max))
    if not any(line.startswith(f"tag choice deficit {lo} {hi} ") for line in report):
        raise ValueError(f"Expected tag choice deficit {lo} {hi}")

    check("single", single, tables, report)
    check("all", scored, tables, report)
    check("early", early, tables, report)
    check("whole", whole, tables, report)
    for day in starts:
        check("omit-" + day, [i for i in single if switches[i][0] != day], tables, report)
    print("Matched 4000 counts and maxima and 14 date omissions")


if __name__ == "__main__":
    main()
