"""Independent recount after score.py verifies files. No imports from the scorer."""

import math
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.io import loadmat

data = Path(sys.argv[1])


def detect(pitch):
    values = pitch.tolist()
    return [
        i
        for i in range(15, len(values) - 5)
        if values[i - 5 : i + 6].index(max(values[i - 5 : i + 6])) == 5
        and values[i] - min(values[i - 15 : i]) >= math.pi / 360
    ]


def prefix(t, marks):
    past = marks[(marks >= t - 300) & (marks + 5 < t)]
    if len(past) < 4:
        return None
    d = sorted(np.diff(past[-4:]).tolist())
    p = d[1]
    age = t - int(past[-1])
    if (
        max(30, 0.8 * p - 1e-10) <= d[0]
        and d[2] <= min(80, 1.2 * p + 1e-10)
        and p <= 5 * age <= 4 * p
    ):
        return int(past[-1]), p, d


def count(times, p):
    # Times relative to L, in eighths of a sample.
    a = len(times) >= 1 and 9 * p <= times[0] <= 11 * p
    b = a and len(times) >= 2 and 17 * p <= times[1] <= 19 * p
    return np.array([a, b], dtype=int)


def verify(tag, start, end):
    m = loadmat(
        data / "S06" / f"{tag}prh10.mat", squeeze_me=True, variable_names=["pitch", "p"]
    )
    marks = np.array(detect(m["pitch"]))
    grid = []
    table = np.zeros((2, 7), dtype=int)
    counts = [[0] * 4 for _ in range(3)]
    any_period = compatible = 0
    for t in range(0, len(m["p"]), 100):
        if not (start <= t <= end and (pre := prefix(t, marks))):
            continue
        grid.append(t)
        last, p, gaps = pre
        seq = [
            8 * (v - last) for v in marks[(marks >= t) & (marks <= t + 200)].tolist()
        ]
        delayed = [v + 2 * p for v in seq if v + 2 * p <= 8 * (t + 200 - last)]
        panels = [
            seq,
            delayed,
            seq[1:],
            sorted([*seq, 10 * p]),
            [v + p for v in seq if v + p <= 8 * (t + 200 - last)],
            delayed[1:],
        ]
        a = np.column_stack([count(panel, p) for panel in panels])
        table[:, :6] += a
        table[:, 6] += a[:, 1] * (1 - a[:, 0])
        for k in (1, 2, 3):
            gained = [int(a[j, k] > a[j, 0]) for j in (0, 1)]
            counts[k - 1][gained[0] + 2 * gained[1]] += 1
        if len(delayed) < 2:
            continue
        candidates = [
            Fraction(delayed[i // 2], k) for i, k in enumerate([9, 11, 17, 19])
        ]
        candidates.extend([Fraction(30), Fraction(80)])
        candidates.extend(Fraction(5 * d, k) for k in (4, 6) for d in gaps)
        candidates.extend([Fraction(5 * (t - last), 4), Fraction(5 * (t - last))])
        valid = [q for q in candidates if count(delayed, q)[1]]
        if valid:
            assert not count(seq, max(valid))[1]
        any_period += bool(valid)
        compatible += any(
            30 <= q <= 80
            and q <= 5 * (t - last) <= 4 * q
            and all(5 * abs(d - q) <= q for d in gaps)
            for q in valid
        )
    print(tag, len(grid), table.tolist(), any_period, compatible)
    print("new alarms", counts)
    lines = (data / "S01/sperm-whale-dialogues.csv").read_text().splitlines()
    rows = [
        (i, round(10 * float(c[-1]), 7), int(c[-2]))
        for i, s in enumerate(lines, 1)
        if s.startswith("sw" + tag[-4:])
        for c in [s.split(",")]
    ]

    def context(t, at):
        last, p, _ = prefix(t, marks)
        n = min(2, sum(at - 100 <= e < at for _, e, _ in rows))
        j = math.ceil(t) - 1
        return np.array([(t - last) / p, p, m["p"][j], m["p"][j] - m["p"][j - 50], n])

    refs = {
        g: context(g, g) for g in grid if not any(g - 10 <= e <= g for _, e, _ in rows)
    }
    for shift in [0, -5, 5, -200]:
        ids, pairs, errors = [], [], []
        for i, at, who in rows:
            t = at + shift
            if who <= 1 or not start <= t <= end or not prefix(t, marks):
                continue
            ids.append(i)
            last, p, _ = prefix(t, marks)
            nxt = marks[(marks >= t) & (marks <= t + 200)][:2]
            errors.append([(int(v) - last - p * k) / p for k, v in enumerate(nxt, 1)])
            here = context(t, at)
            for g, r in refs.items():
                if 100 <= abs(t - g) <= 6000 and np.all(
                    abs(here - r) <= [0.15, 10, 30, 5, 0]
                ):
                    pairs.append((i, g))
        print(shift / 10, ids, pairs, errors if shift == 0 else "shifted")
        assert not pairs


verify("sw14_119a", 7620, 333120)
verify("sw15_085a", 650, 341020)
