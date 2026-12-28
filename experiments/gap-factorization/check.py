"""Verify the projected independence contrast by recursion over set partitions."""
import argparse
import cmath
import csv
import hashlib
import io
import json
import math
from collections import defaultdict
from datetime import date
from functools import lru_cache
from pathlib import Path

import numpy as np


FILES = {
    "S02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "S01": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "pairs": "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b",
}

# Two even slots have zero frequency. Every assignment to the other six
# slots has the same (n-6)(n-7) completions to eight distinct rows.
EVEN = ((2, 2), (1, -1), (1, 1))
ODD = ((2, 1), (1, 0), (0, 1), (1, 2))


def read(path, archive):
    content = Path(path).read_bytes()
    if hashlib.sha256(content).hexdigest() != FILES[archive]:
        raise ValueError(f"wrong {archive} digest")
    records = csv.reader(io.StringIO(content.decode("utf-8-sig"), newline=""))
    header = next(records)
    for i, row in enumerate(records, 2):
        yield i, dict(zip(header, map(str.strip, row), strict=True))


def roster(path, archive, omit):
    if archive == "S02":
        day, group, label, size = "date", "grpvar", "coda_type", "nclicks"
    else:
        day, group, label, size = "Date", "Unit", "CodaType", "nClicks"
    missing = {"", "NA", "#N/A", "NAN", "NONE"}
    cells = defaultdict(list)
    for line, row in read(path, archive):
        if (archive == "S01" and line in omit) or row[size] != "5":
            continue
        if {row[group].upper(), row[label].upper()} & missing:
            continue
        fields = row[day].replace("/", "-").split("-")
        if len(fields) != 3:
            continue
        if archive == "S01":
            fields.reverse()
        try:
            when = date(*map(int, fields)).isoformat()
            gaps = [float(row[f"ICI{j}"]) for j in range(1, 5)]
        except ValueError:
            continue
        if not all(math.isfinite(g) and g > 0 for g in gaps):
            continue
        record = (line, tuple(map(math.log, gaps)))
        cells[when, row[group], row[label]].append(record)
        cells[when, row[group], None].append(record)
    return {k:v for k,v in cells.items() if len(v) >= 10}


def complex_sum(values):
    values = list(values)
    return complex(math.fsum(v.real for v in values), math.fsum(v.imag for v in values))


def project(x):
    return math.fsum([x[0], -2*x[1], x[2]]), math.fsum([x[1], -2*x[2], x[3]])


@lru_cache(None)
def blocks(half):
    """For each subset, possible blocks containing its first slot."""
    slots = half + tuple((-a, -b) for a, b in half)
    options = [[] for _ in range(1 << len(slots))]
    for mask in range(1, len(options)):
        first = mask & -mask
        other = mask ^ first
        sub = other
        while True:
            block = sub | first
            x = sum(a for j, (a, _) in enumerate(slots) if block & (1 << j))
            y = sum(b for j, (_, b) in enumerate(slots) if block & (1 << j))
            k = sub.bit_count()
            options[mask].append((other ^ sub, x, y, (-1)**k*math.factorial(k)))
            if not sub:
                break
            sub = (sub-1) & other
    return options


def distinct(half, mass, n):
    options = blocks(half)

    @lru_cache(None)
    def visit(mask):
        if mask == 0:
            return 1.
        return complex_sum(factor*mass(a, b)*visit(rest)
                           for rest, a, b, factor in options[mask])

    value = visit(len(options)-1)/math.perm(n, 2*len(half))
    if not abs(value.imag) < 1e-9:
        raise ArithmeticError("non-real distinct product")
    return value.real


def statistic(log_rows, h):
    n = len(log_rows)
    if n < 8:
        raise ValueError("need at least eight calls")
    points = list(map(project, log_rows))

    @lru_cache(None)
    def mass(a, b):
        if a == b == 0:
            return float(n)
        if a < 0 or (not a and b < 0):
            return mass(-a, -b).conjugate()
        return complex_sum(cmath.exp(1j*h*(a*x+b*y)) for x, y in points)

    exact = distinct(EVEN, mass, n) - distinct(ODD, mass, n)
    plug = [math.prod(abs(mass(a,b)/n)**2 for a,b in half) for half in (EVEN, ODD)]
    return exact, plug[0]-plug[1]


def cells(pacific, dominica):
    omit = {int(pair[k]) for _, pair in read("tools/coda-pairs.csv", "pairs")
            if pair["table"] == "DominicaCodas" for k in ("line", "other_line")}
    for archive, path in (("S02", pacific), ("S01", dominica)):
        groups = roster(path, archive, omit)
        for h, pooled in ((1., False), (.5, False), (2., False), (1., True)):
            for key in sorted(k for k in groups if (k[2] is None) == pooled):
                day, group, label = key
                lines, values = zip(*groups[key])
                score, plugin = statistic(values, h)
                yield dict(archive=archive, h=h, pooled=pooled, date=day, group=group,
                           type=label, lines=list(lines), score=score, plugin=plugin)


def summaries(rows):
    panels = defaultdict(lambda: defaultdict(list))
    for row in rows:
        k = row["archive"], row["h"], row["pooled"]
        panels[k][row["date"]].append((row["score"], row["plugin"]))
    print("archive h pooled cells dates units plus minus distinct plugin lower upper min_unit max_unit min_year max_year")
    for (archive, h, pooled), dates in panels.items():
        units = defaultdict(list)
        for day in sorted(dates):
            unit = "2015-03-31" if archive == "S01" and day == "2015-04-01" else day
            units[unit].append(np.mean(dates[day], axis=0))
        labels = sorted(units)
        values = np.array([np.mean(units[d], axis=0) for d in labels])
        x = values[:,0]
        rng = np.random.default_rng(352331)
        samples = rng.choice(x, size=(10_000, len(x))).mean(axis=1)
        lo, hi = np.quantile(samples, [.025, .975], method="linear")
        delete_one = (math.fsum(x)-x)/(len(x)-1)
        years = sorted({d[:4] for d in labels})
        delete_year = [np.mean([v for d, v in zip(labels, x) if d[:4] != y]) for y in years]
        numeric = [*values.mean(axis=0), lo, hi, min(delete_one), max(delete_one),
                   min(delete_year), max(delete_year)]
        print(archive, h, int(pooled), sum(map(len, dates.values())), len(dates), len(x),
              int(sum(x>0)), int(sum(x<0)), *(f"{v:.12g}" for v in numeric))


def row_key(row):
    return tuple(row[k] for k in ("archive", "h", "pooled", "date", "group", "type"))


def compare(rows, ledger):
    expected = {row_key(row):row for row in rows}
    if len(expected) != len(rows):
        raise ValueError("duplicate internal cell")
    worst = [0., 0.]
    for line in ledger.read_text(encoding="utf-8").splitlines():
        other = json.loads(line)
        key = row_key(other)
        if key not in expected:
            raise ValueError(f"unknown or duplicated cell {key}")
        reference = expected.pop(key)
        if reference["lines"] != sorted(other["lines"]):
            raise ValueError(f"roster differs for {key}")
        for i, field in enumerate(("score", "plugin")):
            discrepancy = abs(reference[field]-other[field])
            if not discrepancy <= 1e-9:
                raise ValueError(f"disagreement for {key} {field} {discrepancy}")
            worst[i] = max(worst[i], discrepancy)
    if expected:
        raise ValueError(f"{len(expected)} cells missing")
    print("cell rosters agree", len(rows), "maximum absolute differences",
          "distinct", f"{worst[0]:.4g}", "plugin", f"{worst[1]:.4g}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pacific")
    parser.add_argument("dominica")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--cells", action="store_true", help="emit private JSON lines")
    mode.add_argument("--compare", type=Path, help="compare against a private JSONL ledger")
    args = parser.parse_args()
    rows = list(cells(args.pacific, args.dominica))
    if args.cells:
        for row in rows:
            print(json.dumps(row, sort_keys=True, ensure_ascii=False, allow_nan=False))
    elif args.compare:
        compare(rows, args.compare)
    else:
        summaries(rows)


if __name__ == "__main__":
    main()
