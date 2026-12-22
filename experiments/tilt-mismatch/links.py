"""Post hoc. Can both openings of each T-688 match be traced on both tags?"""
import csv
import sys
from collections import defaultdict
from decimal import Decimal
from itertools import accumulate
from pathlib import Path
from runpy import run_path

import numpy as np

incoming = Path(__file__).resolve().parents[1] / "incoming"
reader = run_path(str(incoming / "score.py"))
audit = run_path(str(incoming / "audit.py"))
root = Path(sys.argv[1])
tags = reader["DEV"] + reader["LATER"]
calls, _, disputed = reader["calls_by_tag"](root, tags)
by_line = {c.row: c for seq in calls.values() for c in seq}
with Path(sys.argv[2]).open(newline="") as dev, Path(sys.argv[3]).open(newline="") as later:
    panels = [list(csv.DictReader(f)) for f in (dev, later)]
refs = {int(r["row"]): int(r["ref"]) for panel in panels for r in panel}
for tag in tags:
    bad = {c.row for c in calls[tag] if c.n != 1 + sum(g > 0 for g in c.gaps)}
    print(tag, "other views", sorted(t for t in calls if t[:3] == tag[:3] and t != tag),
          "count conflicts", sorted(bad), "in scored openings", sorted(bad & (refs.keys() | set(refs.values()))))


def complete(c):
    return c.n <= 41 and all(c.gaps[:c.n-1]) and not any(c.gaps[c.n-1:])


def clear(c):
    end = c.t + sum(c.gaps)
    if c.row in disputed or end >= audit["LIMIT"].get(c.tag, 10**6) - 30:
        return False
    return not any(abs(s-u) <= Decimal(".002") for p in calls[c.tag] if p != c
                   for s in accumulate(filter(bool, p.gaps), initial=p.t)
                   for u in accumulate(c.gaps[:c.n-1], initial=c.t))


def matches(c, shift, *, strict=True):
    alt, offset = audit["PAIRS"][c.tag]
    return [(p.row, p.other, 1000*(p.t-c.t-Decimal(offset)-shift), clear(p))
            for p in calls[alt] if abs(p.t-c.t-Decimal(offset)-shift) <= Decimal(".1")
            and p.n == c.n and all(p.gaps[:p.n-1]) and all(c.gaps[:c.n-1])
            and (not strict or (complete(c) and complete(p)))
            and all(abs(x-y) <= Decimal(".002") for x, y in zip(p.gaps[:p.n-1], c.gaps))]


# Lines identified by score.py's two-tag audit. Show all matching labels.
for row in (3608, 2365, 2519):
    a, b = by_line[row], by_line[refs[row]]
    for c in (a, b):
        print("line, nonwearer, clear", c.row, c.other, clear(c),
              "alternate (line, nonwearer, residual ms, clear)", matches(c, 0),
              "displaced candidates", sum(len(matches(c, s)) for s in range(-10, 11) if s))
        if not complete(c):
            print("using first n-1 gaps only", matches(c, 0, strict=False))
    rate, values = reader["sensors"](root, a.tag)
    ticks = [int((a.t+k)*rate) for k in range(-5, 0)]
    pitch, roll = values[ticks, 2:].T
    print("before first click, t-5 to t-1", np.log1p(10*np.ptp(np.sin(roll)*np.cos(pitch))))

# Inspect the one pair matched in both directions, separately from forecasting.
with (root / "retag.csv").open(encoding="utf-8-sig", newline="") as source:
    data = dict(enumerate(csv.DictReader(source), 2))


def pulse(i):
    values = [float(data[i][f"IPI{j}"] or "nan") for j in range(1, by_line[i].n+1)]
    good = [v for v in values if np.isfinite(v) and v > 0 and v != 65535]
    if len(good) < 3:
        raise ValueError(f"Insufficient pulses at line {i}")
    return np.median(good)


for i, j in ((2518, 2231), (2519, 2232)):
    views = [pulse(i), pulse(j)]
    signatures = {"090a": 3.458, "090b": 3.342}  # T-297, PR #747
    nearest = min(signatures, key=lambda tag: abs(signatures[tag]-np.mean(views)))
    print(i, j, "IPI medians and mean, nearest", *views, np.mean(views), nearest)
for i in (396, 3608):
    c = by_line[i]
    print(i, "declared", c.n, "positive gaps", sum(g > 0 for g in c.gaps),
          "sum minus Duration", sum(c.gaps)-Decimal(data[i]["Duration"]))
for panel in panels:
    clean, dropped = defaultdict(list), []
    for r in panel:
        if all(complete(by_line[int(r[key])]) for key in ("row", "ref")):
            clean[r["tag"]].append(float(r["gain"]))
        else:
            dropped.append(r["row"])
    print("incomplete pairs at A lines", dropped, "remaining date-mean gain, no refit",
          np.mean([np.mean(v) for v in clean.values()]))
