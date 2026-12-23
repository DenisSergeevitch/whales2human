"""T-1028 post hoc controls on the unchanged development forecasts."""
from collections import Counter, defaultdict
from decimal import Decimal
import csv
import hashlib
from pathlib import Path
import sys

import numpy as np


def rows(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected input {path.name}")
    with path.open(encoding="utf-8-sig", newline="") as src:
        return dict(enumerate(csv.DictReader(src), 2))


def crosswalk(s19, s01):
    source = [(Decimal(r["TsTo"]), r["REC"][6:9]) for r in s01.values()
              if r["REC"][:6] == "sw061b"]
    sections = {}
    multiple = []
    for line, r in s19.items():
        if (r["Tag"], r["REC"]) != ("sw061b", "sw061b00"):
            continue
        t = Decimal(r["TsTo"])
        hits = [s for u, s in source if abs(u - t) <= Decimal(".0001")]
        if len(set(hits)) != 1:
            raise ValueError(f"No unique section for S19A line {line}")
        if len(hits) > 1:
            multiple.append(line)
        sections[line] = hits[0]
    print("multiple rows, one section", multiple)
    return sections


def forecasts(path, sections):
    trials = []
    for line in path.read_text().splitlines():
        if not line.startswith("trial sw"):
            continue
        (_, tag, rec, prev, anchor, cue, ret, k, late, y, guard,
         own, context, updated, gain) = line.split()
        unit = rec
        if (tag, rec) == ("sw061b", "sw061b00"):
            # Fail if the previous B, anchor, A and return straddle sections.
            section, = {sections[int(i)] for i in (prev, anchor, cue, ret)}
            unit = rec + "-" + section
        trials.append((tag, rec, unit, int(k), int(late), int(y), float(context)))
    if len(trials) != 256 or sum(r[5] for r in trials) != 44:
        raise ValueError("Expected the development --details file")
    return trials


def controls(trials, split):
    by_unit, cells = defaultdict(list), defaultdict(list)
    for i, (tag, rec, unit, k, *_) in enumerate(trials):
        key = (tag, unit if split else rec)
        by_unit[key].append(i)
        cells[key, k].append(i)
    counts = Counter(r[0] for r in trials)  # one primary tag per date
    weights = np.array([1 / (len(counts) * counts[r[0]]) for r in trials])
    late, y, p = np.array([r[4:] for r in trials]).T

    def gain(flag):
        return y * (flag - .5) - np.log2(1 - p + p * 2. ** (flag - .5))

    observed = weights @ gain(late)
    # First appearance in score.py output, then anchor and tick order inside.
    rng = np.random.default_rng(1028)
    shifted = late.copy()
    wins = 0
    for _ in range(999):
        for ids in by_unit.values():
            j = int(rng.integers(len(ids)))
            shifted[ids] = late[ids[-j:] + ids[:-j]]
        wins += int(observed > weights @ gain(shifted) + 1e-12)

    q = np.zeros(len(y))
    mixed = []
    for ids in cells.values():
        q[ids] = late[ids].mean()
        if np.ptp(late[ids]) and np.ptp(y[ids]):
            mixed.append(len(ids))
    expected = weights @ ((1 - q) * gain(0) + q * gain(1))
    print("split" if split else "pooled", len(trials), len(by_unit),
          f"{observed:+.8f}", wins, len(cells), f"{expected:+.8f}",
          len(mixed), sum(mixed))


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit("usage: sections.py S19A.csv S01.csv dev.txt")
    a, b, dev = map(Path, sys.argv[1:])
    s19 = rows(a, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    s01 = rows(b, "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
    sections = crosswalk(s19, s01)
    trials = forecasts(dev, sections)
    print("marks", sorted(Counter(sections.values()).items()))
    print("decisions", Counter(r[2] for r in trials if r[1] == "sw061b00"))
    print("control n units gain wins cells reassigned mixed_cells mixed_n")
    for split in (False, True):
        controls(trials, split)
