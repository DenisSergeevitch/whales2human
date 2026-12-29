"""Rebuild time slices from the beginning of each UTC second and compare all decisions."""

from collections import Counter
from hashlib import sha256
from itertools import combinations
import math
import sys
from pathlib import Path
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from scipy.signal import butter, filtfilt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


def independent(data):
    # Transfer-function filter with the same odd padding length as four SOS sections.
    a, b = butter(4, [0.04, 0.40], btype="band")
    result = []
    ratios = []
    for x in data:
        if np.isfinite(x).all() and np.ptp(x) > 0:
            signal = filtfilt(a, b, x, padlen=27)
            power = np.sqrt(np.add.reduceat(signal**2, np.arange(0, 8000, 50)) / 50)
            offset = np.abs(np.arange(-3975, 4000, 50))
            background = np.median(power[offset >= 500])
            ratio = max(power[offset <= 150]) / background if background > 0 else 0
        else:
            signal = np.zeros(8000)
            ratio = 0
        ratios.append(ratio)
        result.append(signal)
    edges = {}
    for i, j in combinations(range(4), 2):
        key = (i, j)
        u = result[i][3750:4250].copy()
        u -= np.mean(u)
        w = sliding_window_view(result[j], 500)[3705:3796].copy()
        w -= w.mean(axis=1)[:, None]
        denom = np.linalg.norm(w, axis=1) * np.linalg.norm(u)
        edges[key] = np.max((w @ u)[denom > 0] / denom[denom > 0]) if np.any(denom > 0) else -1

    def hits(t):
        return {
            (i, j) for (i, j), r in edges.items() if r >= 0.55 and ratios[i] >= t and ratios[j] >= t
        }

    nominated = hits(3)
    side = {pair for pair in nominated if 0 not in pair}
    strong = {pair for pair in hits(math.pow(10, 13 / 20)) if 0 not in pair}
    return (
        dict(sides=bool(side), all=len(side) == 3, strict=bool(strong), top=bool(nominated - side)),
        ratios,
        edges,
    )


def block(root, source, sensor, n):
    def read(channel):
        def one(when):
            key = sha256(f"{source}/{sensor}/Tetra-{channel}/{when}".encode()).hexdigest()
            part = (root / (key + ".f32")).read_bytes()
            assert len(part) == 400000
            return part

        seconds = (n - 4000) // 100000
        offset = 4 * (n - 4000 - 100000 * seconds)
        buf = one(seconds)[offset:]
        if len(buf) < 32000:
            buf += one(seconds + 1)
        return np.frombuffer(buf[:32000], dtype="<f4")

    return np.array([read(ch) for ch in ("Top", "A", "B", "C")], dtype=float)


def run(parent, nav, root):
    from study import load
    from audit import reparse
    from acoustic import features, assess, LINKS, slice4

    counts = Counter()
    peak_error = corr_error = 0.0
    linked = load(parent, nav)
    count = 0
    table = list(reparse(HERE.parents[1], nav))
    for record, original in zip(table, linked, strict=True):
        if not original.parent:
            continue
        group, _, _, _, stamps = record
        name = group[0][3]
        for row in stamps:
            for j, mark in enumerate(row):
                letter = "ABCD"[j]
                baseline = 100000 * int(group[0][4]) + round(mark / 10) + 25
                for delta in (-13700, 0, 13700):
                    trace = block(root, name, letter, baseline + delta)
                    assert np.array_equal(
                        trace, slice4(root, name, letter, baseline + delta), equal_nan=True
                    )
                    ans, levels, rhos = independent(trace)
                    peak, cross = features(trace)
                    assert ans == assess(peak, cross)
                    peak_error = max(peak_error, max(abs(peak[i] - levels[i]) for i in range(4)))
                    corr_error = max(
                        corr_error, max(abs(z - rhos[idx]) for idx, z in zip(LINKS, cross))
                    )
                    if ans["sides"]:
                        counts[delta] += 1
                    count += 1
        if count % 240 == 0:
            print("Compared", count, flush=True)
    assert count == 1128
    print(
        "Window comparisons",
        count,
        "screen decisions",
        count * 4,
        "matches in shifted and real",
        dict(counts),
    )
    print("Maximum discrepancies of level ratio and correlation", peak_error, corr_error)


if __name__ == "__main__":
    if len(sys.argv) != 4 or not __debug__:
        raise SystemExit("check_audio.py PARENT NAVIGATION AUDIO")
    run(*map(Path, sys.argv[1:]))
