"""Independent reconstruction of the day comparison and the own-history split."""

import csv
import math
import sys
from collections import defaultdict
from pathlib import Path
from statistics import median

import numpy as np
from scipy.optimize import brentq

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import s06
from audit import verify_inputs

START = {
    "sw14_106a": 9925,
    "sw14_114a": 3050,
    "sw14_119a": 697,
    "sw15_078b": 642,
    "sw15_091b": 5373,
}


def windows(c, n):
    first = math.floor(c) + 1
    return range(first, min(n, first + 120)) if 0 <= first < n else ()


def mask(rows, tag, n):
    missing = set()
    for other, calls in rows.items():
        if other == tag or other[:-1] != tag[:-1]:
            continue
        pair = [
            (a, a - b)
            for a, _, _, x in calls
            for b, _, _, y in rows[tag]
            if len(x) == len(y) >= 3 and all(abs(i - j) < 0.002 for i, j in zip(x, y))
        ]
        if len(pair) < 4:
            continue
        anchor = median(d for a, d in pair)
        selected = [(a, d) for a, d in pair if abs(d - anchor) < 15]
        for t, dur, own, _ in calls:
            if own and selected:
                ids = np.argsort([abs(a - t) for a, d in selected])[:5]
                aligned = t - median(selected[i][1] for i in ids)
                if START.get(tag, 0) <= aligned < n and all(
                    abs(aligned - b) >= 3 for b, *_ in rows[tag]
                ):
                    missing.update(windows(aligned + dur, n))
    return missing


def extract(folder):
    rows = defaultdict(list)
    with (folder / "retag.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["Focal"] == "":
                continue
            name = "sw" + r["Date"][-2:] + "_" + r["Tag"][-4:]
            size = int(float(r["nClicks"]))
            # The only oversized row is on 061b, with no companion file to align.
            if size > 41:
                assert name == "sw15_061b"
            gaps = [float(r[f"ICI{i}"] or 0) for i in range(1, min(size, 41))]
            rows[name].append(
                (float(r["TsTo"]), float(r["Duration"] or 0), int(float(r["Focal"])), gaps)
            )
    assert len(rows) == 22
    for tag in sorted(rows):
        (src,) = (folder / "S06").glob(tag + "prh*.mat")
        m = s06.loadmat(src, variable_names=["p", "fs"])
        fs = m["fs"].item()
        z = m["p"].ravel().astype(float)
        n = int(len(z) / fs)
        # Each bin starts at the first index whose sample time is at least s.
        starts = np.searchsorted(np.arange(len(z)) / fs, np.arange(n + 1))
        p = np.add.reduceat(z[: starts[-1]], starts[:-1]) / np.diff(starts)
        begin = START.get(tag, 0)
        flags = [set(), set()]
        for t, dur, own, _ in rows[tag]:
            if own or begin <= t + dur < n:
                flags[own].update(windows(t + dur, n))
        missing = mask(rows, tag, n)
        # The final at-risk second in a gap between deep samples is a departure.
        risk = np.flatnonzero((np.arange(n) >= begin + 10) & (p <= 10) & (p - np.roll(p, 10) < 1))
        deep = np.flatnonzero(p >= 50)
        groups = np.searchsorted(deep, risk)
        for i, (s, group) in enumerate(zip(risk, groups)):
            departed = group < len(deep) and (i + 1 == len(risk) or groups[i + 1] != group)
            age = s - deep[group - 1] if group else math.inf
            exposure = s in flags[0]
            cell = (tag, int(p[s] > 2), 0 if age < 300 else 1 if age < 900 else 2)
            if departed and exposure:
                print("exposed departure", cell, s, "own", s in flags[1])
            yield cell, exposure, int(departed), s in flags[1], s - 120 in flags[1], s in missing


def score(records, mode):
    cells = defaultdict(lambda: [0] * 4)
    for cell, exposed, departed, recent, earlier, lost in records:
        if lost and not exposed and mode != "no-mask":
            continue
        if mode == "no-skips" and cell[0][:-1] in ("sw15_078", "sw15_091"):
            continue
        if mode in ("own", "none") and recent != (mode == "own"):
            continue
        key = cell if mode == "parent" else (*cell, earlier if mode == "earlier" else recent)
        cells[key][int(not exposed)] += 1
        cells[key][2 + int(not exposed)] += departed
    both = {k: v for k, v in cells.items() if v[0] * v[1]}
    if mode == "repool":
        merged = defaultdict(lambda: [0] * 4)
        for k, v in both.items():
            merged[k[:-1]] = [a + b for a, b in zip(merged[k[:-1]], v)]
        both = merged
    trials = [v for v in both.values() if v[2] + v[3]]
    counts = tuple(map(sum, zip(*both.values())))
    expected = sum((a + b) * e / (e + u) for e, u, a, b in trials)
    seen = sum(a for e, u, a, b in trials)
    assert seen in (0, 1)

    def tail(r):
        # P(no exposed departure), plus P(exactly one) when the single event remains.
        p0 = math.prod((u / (u + r * e)) ** (a + b) for e, u, a, b in trials)
        return p0 * (1 + seen * r * sum((a + b) * e / u for e, u, a, b in trials))

    upper = brentq(lambda r: tail(r) - 0.025, 0, 1e6) if tail(1e6) < 0.025 else math.inf
    print(mode, counts, f"expected {expected:.4f} upper {upper:.4f}")
    return counts, round(expected, 4), round(upper, 4)


if __name__ == "__main__":
    root = Path(sys.argv[1])
    verify_inputs(root)
    sample = list(extract(root))
    published = {
        "parent": ((8094, 64647, 1, 47), 5.9507, 0.7151),
        "none": ((2247, 51696, 0, 31), 0.8524, 4.6559),
        "own": ((4014, 523, 1, 0), 0.9316, math.inf),
        "split": ((6261, 52219, 1, 31), 1.7840, 4.7478),
        "earlier": ((7268, 61831, 1, 43), 3.7481, 1.2705),
        "no-mask": ((6261, 53180, 1, 32), 1.7985, 4.6539),
        "no-skips": ((5182, 35170, 1, 29), 1.7381, 5.0683),
        "repool": ((6261, 52219, 1, 31), 2.9175, 1.9180),
    }
    for mode, reference in published.items():
        if score(sample, mode) != reference:
            raise ValueError("Mismatch in " + mode)
