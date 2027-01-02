"""Can one known broadcast support two stable groups of side delays?"""
from collections import Counter, defaultdict
import csv
from datetime import datetime
from itertools import combinations
import json
from pathlib import Path
from statistics import mean, median
import sys

import numpy as np
from scipy.signal import correlate, find_peaks, sosfiltfilt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "layered-clock"))
from calibration import FILTER, SHORT, peak, trace
from calibration_data import FMT, digest

THRESHOLD = .15
MODES = ("listed", "shift", "next")
STAGES = ("peaks", "gap", "drive", "side", "spread", "complete")


def validate(folder):
    expected = json.loads((ROOT / "layered-clock/expected/calibration.json").read_text())
    count, sha = digest(folder)
    if (count, sha) != (expected["input_count"], expected["digest"]):
        raise ValueError("unexpected #4581 inputs")
    with (ROOT / "drive-index/roster.tsv").open() as f:
        keys = list(csv.DictReader(f, delimiter="\t"))
    if len(keys) != 180 or [int(r["index"]) for r in keys] != list(range(180)):
        raise ValueError("unexpected index")
    times = [datetime.strptime(r["utc_key"], FMT) for r in keys]
    if (any(t.date().isoformat() != "2024-01-12" for t in times[129:])
            or any((b-a).total_seconds() < 21 for a, b in zip(times, times[1:]))):
        raise ValueError("unexpected or overlapping schedule")
    return expected


def scores(x, y, start, left, right):
    """Absolute Pearson values for all integer shifts from left through right."""
    n = 2000
    u = x[start:start+n]
    v = y[start+left:start+right+n]
    if left + start < 0 or len(v) != right-left+n or len(u) != n:
        raise ValueError("incomplete search")
    u = u - u.mean()
    def roll(z):
        cum = np.r_[0., np.cumsum(z)]
        return cum[n:] - cum[:-n]
    norm = np.sqrt((u @ u) * np.maximum(0., roll(v*v) - roll(v)**2/n))
    num = abs(correlate(v, u, method="fft", mode="valid"))
    return np.divide(num, norm, out=np.zeros_like(num), where=norm > 0)


def block(x, signals, start, centre):
    top, *sides = signals
    left = centre - 800
    grid = scores(x, top, start, left, centre + 800)
    peaks, _ = find_peaks(grid, height=THRESHOLD, distance=60)
    if len(peaks) < 2:
        return "peaks", None
    a, b = peaks[:2] + left
    if not 60 <= b-a <= 250:
        return "gap", None
    if scores(x, x, start, b-a, b-a)[0] >= THRESHOLD:
        return "drive", None
    vectors = []
    for lag in (a, b):
        found = [peak(x, y, start, 2000, lag-28, lag+28) for y in sides]
        if min(rho for rho, _ in found) < THRESHOLD:
            return "side", None
        t = [lag] + [p for _, p in found]
        if max(t)-min(t) > 28:
            return "spread", None
        vectors.append(tuple(t[j]-t[i] for i, j in combinations((1, 2, 3), 2)))
    return "complete", vectors


def pair(x, signals, centre):
    blocks = []
    for start in SHORT:
        reason, vectors = block(x, signals, start, centre)
        if reason != "complete":
            return reason, None
        blocks.append(vectors)
    return "complete", blocks


def screen(folder):
    expected = validate(folder)
    drives = [sosfiltfilt(FILTER, trace(folder, f"u{i}")) for i in range(129, 180)]
    accepted = {m: {} for m in MODES}
    print("file views long_pass below_threshold decoy_veto")
    print("short first_failure: peaks gap drive side spread complete")
    for f in range(3):
        long = Counter()
        short = {k: Counter() for k in MODES}
        for i in range(17):
            j = 129 + 17*f + i
            x = drives[j-129]
            other = drives[17*f + (i+1) % 17]
            for buoy in "ABCD":
                top = sosfiltfilt(FILTER, trace(folder, f"p{j}{buoy}0"))
                rho, lag = peak(x, top, 12000, 20000, 0, 65000)
                alt, _ = peak(other, top, 12000, 20000, 0, 65000)
                if rho < THRESHOLD or alt >= THRESHOLD:
                    long["weak" if rho < THRESHOLD else "veto"] += 1
                    continue
                long["pass"] += 1
                signals = [top] + [sosfiltfilt(FILTER, trace(folder, f"p{j}{buoy}{c}"))
                                   for c in (1, 2, 3)]
                for name, key, centre in (("listed", x, lag), ("shift", x, lag+13700),
                                          ("next", other, lag)):
                    reason, blocks = pair(key, signals, centre)
                    short[name][reason] += 1
                    if blocks is not None:
                        accepted[name][f, i, buoy] = blocks
        if long["pass"] != expected["by_file"][f]["assigned"]:
            raise ValueError("association count differs from #4581")
        print(f+1, sum(long.values()), long["pass"], long["weak"], long["veto"])
        for mode in MODES:
            print(mode, *(short[mode][k] for k in STAGES))
    return accepted


def gate(accepted):
    starts = Counter(f for f, i in {(f, i) for f, i, b in accepted["listed"]})
    enough = sum(starts.values()) >= 10 and sum(n >= 3 for n in starts.values()) >= 2
    clean = not accepted["shift"] and not accepted["next"]
    return starts, enough, clean


def costs(blocks):
    (a, b), (c, d) = blocks
    def dist(u, v):
        return median(abs(i-j) for i, j in zip(u, v, strict=True))
    return dist(a, c) + dist(b, d), dist(a, d) + dist(b, c)


def rate(rows, margin=0):
    by_start = defaultdict(list)
    for (f, i, buoy), (own, swap) in rows.items():
        by_start[f, i].append(.5 if abs(own-swap) <= margin else float(own < swap))
    return mean(mean(x) for x in by_start.values()) if by_start else None


def outcomes(rows, margin=0):
    signs = [0 if abs(b-a) <= margin else np.sign(b-a) for a, b in rows.values()]
    return tuple(signs.count(sign) for sign in (1, 0, -1))


def display(x):
    return "-" if x is None else f"{x:.6f}"


def compare(chosen):
    rows = {key: costs(v) for key, v in chosen.items()}
    print("scope wins ties losses mean_per_start")
    print("all", *outcomes(rows), display(rate(rows)))
    omit = []
    for f in range(3):
        sub = {k: r for k, r in rows.items() if k[0] == f}
        omit.append(rate({k: r for k, r in rows.items() if k[0] != f}))
        print("file", f+1, *outcomes(sub), display(rate(sub)), "omit", display(omit[-1]))
    for buoy in "ABCD":
        sub = {k: r for k, r in rows.items() if k[2] == buoy}
        print("buoy", buoy, *outcomes(sub), display(rate(sub)))
    print("margin_four", *outcomes(rows, 4), display(rate(rows, 4)))
    print("omit_final", display(rate({k: r for k, r in rows.items() if k[1] != 16})))
    # Anonymous ordinal in file, start and buoy order among eligible views.
    for sign, name in ((-1, "loss"), (0, "tie"), (1, "win")):
        for j, (a, b) in enumerate(rows.values(), 1):
            if np.sign(b-a) == sign:
                print(name, "example", j, a, b)
                if sign != -1:
                    break
    passed = rate(rows) >= .60 and min(omit) > .50 and rate(rows, 4) > .50
    print("prediction", "pass" if passed else "fail")


def run(folder):
    result = screen(folder)
    starts, enough, clean = gate(result)
    print("transmissions by file", *(starts[i] for i in range(3)))
    for name in MODES:
        print(name, "views", len(result[name]), "starts", len({key[:2] for key in result[name]}))
    print("coverage", enough, "controls", clean)
    if enough and clean:
        compare(result["listed"])
    else:
        print("stop before assignment")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable input assertions")
    run(Path(sys.argv[1]))
