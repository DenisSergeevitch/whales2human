"""Can two receivers agree without the voltage key? Tests on speaker recordings only."""

from itertools import combinations
from pathlib import Path
import json
import math
import sys

import numpy as np
from scipy.signal import sosfiltfilt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from calibration import FILTER, peak, trace
from sweep_data import KEYS, fingerprint
from transfer import pressure

BUOYS = "ABCD"
ENDS = {145, 162, 179}


def ticks(path, k):
    points = np.fromfile(path / ("x" + k + ".f64"), "<f8").reshape(-1, 4)
    d = math.dist(points[0, :3], points[1, :3])
    return round(100000 * (d / 1469.1 + 0.00095))


def edge(a, b, delay1, delay2, shift, match):
    middle = delay2 - delay1 + shift
    for ref in a:
        hits = []
        for start in (2000, 10500):
            hits.append(
                sum(
                    match(ref, y, start + delay1, 8000, middle - 800, middle + 800)[0] >= 0.15
                    for y in b
                )
            )
        if min(hits) >= 3:
            return True
    return False


def direct(folder, j, match):
    p = [pressure(folder, j, k) for k in BUOYS]
    times = [ticks(folder, str(j) + s) for s in BUOYS]
    return [
        sum(
            edge(p[a], p[b], times[a], times[b], shift, match) for a, b in combinations(range(4), 2)
        )
        for shift in (0, 13700)
    ]


def sweep(folder, j, match):
    x = sosfiltfilt(FILTER, trace(folder, f"u{j}"))
    counts = [0, 0]
    for s in BUOYS:
        value = ticks(folder, str(j) + s)
        waves = [sosfiltfilt(FILTER, trace(folder, f"p{j}{s}{c}")) for c in range(4)]
        for i, z in enumerate((value, value + 3500)):
            if z + 400 + 15500 + 12500 > 100000:
                raise ValueError("Trial does not fit")
            hits = [
                sum(match(x, y, t, 12500, z - 400, z + 400)[0] >= 0.15 for y in waves)
                for t in (2000, 15500)
            ]
            counts[i] += int(min(hits) >= 3)
    return counts


def analyse(speaker, extra, tones=None, match=peak):
    def summarize(data):
        result = {}
        for label, keys in (
            ("november", [i for i in data if i < 129]),
            ("other", [i for i in data if i >= 129 and i not in ENDS]),
            ("last", sorted(ENDS)),
        ):
            totals = [sum(data[j][i] >= 3 for j in keys) for i in (0, 1)]
            result[label] = dict(
                n=len(keys), matched=totals[0], shifted=totals[1], counts=[data[j] for j in keys]
            )
        return result

    shared = summarize(
        {
            j: direct(speaker if j >= 129 else extra, j, match)
            for j in [78, 79, 80, 81] + list(range(129, 180))
        }
    )
    controls = (
        shared["other"]["matched"] >= 40
        and shared["november"]["matched"] >= 3
        and not any(v["shifted"] for v in shared.values())
    )
    out = dict(
        shared=shared,
        shared_controls=controls,
        shared_forecast=controls and not shared["last"]["matched"],
    )
    if tones:
        out["fingerprint"] = list(fingerprint(tones))
        t = summarize({j: sweep(tones, j, match) for j in KEYS})
        out["sweep"] = t
        out["sweep_controls"] = (
            t["other"]["matched"] >= 5
            and t["november"]["matched"] >= 3
            and not any(v["shifted"] for v in t.values())
        )
    return out


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 5:
        raise SystemExit("shared.py CALIBRATION EXTRA SWEEPS EXTERNAL_JSON")
    sp, other, tones, out = map(Path, sys.argv[1:])
    if out.resolve().is_relative_to(HERE.parents[1]):
        raise SystemExit("Use an output outside the checkout")
    result = analyse(sp, other, tones)
    with out.open("x") as f:
        f.write(json.dumps(result, indent=2, sort_keys=True) + "\n")
    for mode in ["shared", "sweep"]:
        print(mode, {k: (d["matched"], d["n"], d["shifted"]) for k, d in result[mode].items()})
