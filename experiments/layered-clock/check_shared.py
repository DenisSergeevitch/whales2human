"""Recalculate speaker sharing with transfer-function filtering and separate FFTs."""

import json
from pathlib import Path
import sys
from itertools import combinations
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from check_calibration import signal
from check_front import sequence
from sweep_data import KEYS


def observations(root, j, s, sweep):
    tag = str(j) + s
    v = np.fromfile(root / f"x{tag}.f64", "<f8").reshape(-1, 4)
    t = 95 + round(100000 * np.linalg.norm(v[1, :3] - v[0, :3]) / 1469.1)
    e = "" if sweep or j >= 129 else "_0"
    return t, [signal(root, f"p{tag}{c}{e}") for c in (0, 1, 2, 3)]


def beats(x, y, start, n, left, right):
    a, z = sequence(x, y, start, n, left, right)
    return float(np.max(abs(a) / z)) >= 0.15


def repeat(j, folder, sweep):
    rows = [observations(folder, j, s, sweep) for s in "ABCD"]
    result = []
    if sweep:
        drive = signal(folder, f"u{j}")
        for shift in (0, 3500):
            votes = 0
            for near, x in rows:
                r = shift + near
                votes += int(
                    all(
                        sum(beats(drive, w, s, 12500, r - 400, r + 400) for w in x) >= 3
                        for s in (2000, 15500)
                    )
                )
            result.append(votes)
    else:
        for shift in (0, 13700):
            votes = 0
            for (a, x), (b, y) in combinations(rows, 2):
                d = b - a + shift
                scores = np.array(
                    [
                        [
                            sum(beats(i, k, a + s, 8000, d - 800, d + 800) for k in y)
                            for s in (2000, 10500)
                        ]
                        for i in x
                    ]
                )
                votes += int(np.max(np.min(scores, axis=1)) >= 3)
            result.append(votes)
    return result


def verify(sp, extra, sweep, report):
    for mode, ids in [("shared", [78, 79, 80, 81] + list(range(129, 180))), ("sweep", KEYS)]:
        expected = report[mode]
        for tag, group in [
            ("november", [j for j in ids if j < 129]),
            ("last", [145, 162, 179]),
            ("other", [j for j in ids if j >= 129 and j not in (145, 162, 179)]),
        ]:
            results = [
                repeat(j, sweep if mode == "sweep" else sp if j >= 129 else extra, mode == "sweep")
                for j in group
            ]
            assert results == expected[tag]["counts"]
        print(mode, len(ids), "sets and shifts reproduced")


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 5:
        raise SystemExit("check_shared.py CALIBRATION EXTRA SWEEPS PREVIOUS_REPORT")
    a, b, c, r = map(Path, sys.argv[1:])
    verify(a, b, c, json.loads(r.read_bytes()))
