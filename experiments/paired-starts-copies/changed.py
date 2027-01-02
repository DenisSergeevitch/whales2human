#!/usr/bin/env python3
"""In how many pairs of output.txt, screen C, did the voices change into the split-five rhythm, and in how many did they have it already?

  python3 -I experiments/paired-starts-copies/changed.py "$D/S01/sperm-whale-dialogues.csv"

Pairs, previous calls and the split-five rule are those of w03-part5-date-split.py, written again from its text. Standard library only."""

import csv
import hashlib
import pathlib
import random
import sys
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parents[2]
SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DRAWS, EPS = 20000, 1e-9

if len(sys.argv) != 2:
    sys.exit(__doc__)
source = pathlib.Path(sys.argv[1]).read_bytes()
if hashlib.sha256(source).hexdigest() != SHA:
    sys.exit("another version of sperm-whale-dialogues.csv")


def split_five(call):
    g = call["gaps"]
    return (
        len(g) == 4
        and all(0.2 - EPS <= x <= 0.32 + EPS for x in g[:2])
        and all(0.1 - EPS <= x <= 0.2 + EPS for x in g[2:])
        and g[0] + g[1] >= 1.4 * (g[2] + g[3]) - EPS
    )


recordings = defaultdict(list)
for number, row in enumerate(csv.DictReader(source.decode().splitlines()), 2):
    gaps = [float(row[f"ICI{i}"] or 0) for i in range(1, min(int(float(row["nClicks"])), 29))]
    start = float(row["TsTo"])
    call = dict(line=number, voice=row["Whale"], start=start, end=start + float(row["Duration"]), gaps=gaps)
    recordings[row["REC"]].append(call)

day = dict(line.split("\t")[:2] for line in (ROOT / "experiments/s01-recording-dates.tsv").read_text().splitlines()[1:])
twins = defaultdict(set)
for row in csv.DictReader((ROOT / "tools/coda-pairs.csv").open()):
    if row["table"] == "dialogues":
        twins[int(row["line"])].add(int(row["other_line"]))
        twins[int(row["other_line"])].add(int(row["line"]))

pairs, seen, exchange = [], set(), 0
for name in sorted(recordings):
    calls = sorted(recordings[name], key=lambda c: c["start"])
    last = None
    for a, b in zip(calls, calls[1:] + [None]):
        exchange += last is None or a["start"] - last > 60
        last = max(last or 0, a["end"])
        if b is None or a["voice"] == b["voice"] or b["start"] - a["start"] > 1.5 + EPS or not (a["gaps"] and b["gaps"]):
            continue
        before = [
            max((c for c in calls if c["voice"] == now["voice"] and c["end"] <= a["start"] + EPS), key=lambda c: c["start"], default=None)
            for now in (a, b)
        ]
        if None in before or any(now["start"] - c["start"] > 16 + EPS for now, c in zip((a, b), before)):
            continue
        if any(frozenset((x, y)) in seen for x in twins[a["line"]] for y in twins[b["line"]]):
            continue
        seen.add(frozenset((a["line"], b["line"])))
        earlier = sum(map(split_five, before))
        had = earlier if split_five(a) and split_five(b) else None
        pairs.append(dict(day=day[name[:6]], exchange=exchange, lag=b["start"] - a["start"], earlier=earlier, had=had, lines=(a["line"], b["line"])))


def excess(units):
    close_hits, close, far_hits, far = map(sum, zip(*units))
    return 100 * (close_hits / max(close, 1) - far_hits / max(far, 1))


for title, inside in ("development dates", lambda d: d < "2015-04-01"), ("dates scored before", lambda d: d >= "2015-04-01"):
    chosen = [p for p in pairs if inside(p["day"])]
    print(title + ", both calls with the split-five rhythm")
    print(f"  {'':<16}{'both have it':>14}{'both changed':>14}{'one changed':>13}{'both had it':>13}")
    for label, near in ("close", True), ("farther", False):
        group = [p for p in chosen if (p["lag"] <= 0.25 + EPS) == near]
        count = [sum(p["had"] == k for p in group) for k in range(3)]
        print(f"  {label:<16}{f'{sum(count)}/{len(group)}':>14}{count[0]:>14}{count[1]:>13}{count[2]:>13}")
    print("  both have it now, of all pairs by who had it before (split by @cheack)")
    print(f"  {'':<16}{'neither had it':>16}{'one had it':>12}{'both had it':>13}")
    for label, near in ("close", True), ("farther", False):
        group = [p for p in chosen if (p["lag"] <= 0.25 + EPS) == near]
        cells = [f"{sum(p['had'] == k for p in group)}/{sum(p['earlier'] == k for p in group)}" for k in range(3)]
        print(f"  {label:<16}{cells[0]:>16}{cells[1]:>12}{cells[2]:>13}")
    for label, hit in ("both have it", lambda p: p["had"] is not None), ("both changed", lambda p: p["had"] == 0):
        units = defaultdict(lambda: [0] * 4)
        for p in chosen:
            side = 0 if p["lag"] <= 0.25 + EPS else 2
            units[p["exchange"]][side] += hit(p)
            units[p["exchange"]][side + 1] += 1
        units, rng = list(units.values()), random.Random(4038)
        draws = sorted(excess(rng.choices(units, k=len(units))) for _ in range(DRAWS))
        print(f"  {label}: {excess(units):+.1f} points, 95% {draws[DRAWS // 40]:+.1f} to {draws[-DRAWS // 40 - 1]:+.1f}, {len(units)} exchanges drawn")
    changed = [f"{p['lines'][0]}/{p['lines'][1]} ({p['day']}, {1000 * p['lag']:.0f} ms)" for p in chosen if p["had"] == 0]
    print("  both changed, lines: " + ", ".join(changed))
