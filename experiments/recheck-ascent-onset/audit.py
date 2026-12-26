
"""Reconstruct the published ascent boundary and audit its pressure history."""
import argparse
import json
import math
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inputs import FILES, OVERLAP, depth_inputs, read_listings


def rows(raw):
    depth = np.where(np.isnan(raw), 0, raw)
    edges = np.flatnonzero(np.diff(np.r_[False, depth >= 10, False]))
    ordinal = 0
    for a, b in zip(edges[::2], edges[1::2]):
        maximum = depth[a:b].max()
        if a <= 60 or b == len(depth) or maximum < 200:
            continue
        ordinal += 1
        end = int(a + np.flatnonzero(depth[a:b] >= .8 * maximum)[-1])
        if end - a <= 300:
            continue
        ticks = np.arange(a + 300, min(end, a + 5400) + 1, 10)
        use = ~np.isnan(raw[ticks]) & ~np.isnan(raw[ticks - 30])
        for tick in ticks[use]:
            yield ordinal, int(a), int(b), int(tick), end


def coverage(depth, fs, on, off, faults, start, stop):
    low, high = math.floor(start * fs), math.ceil(stop * fs)
    failures = []
    if start < on or stop >= off:
        failures.append("attachment")
    if low < 0 or high >= len(depth) or not np.isfinite(depth[low:high + 1]).all():
        failures.append("native coverage")
    if any(start <= b + 1 and a - 1 <= stop for a, b in faults):
        failures.append("pressure fault")
    return failures


def tag_result(tag, depth, fs, on, off, faults, listings):
    seconds = np.arange(int((len(depth) - 1) / fs))
    raw = depth[np.rint(seconds * fs).astype(int)]
    counts = Counter()
    misses, lead, excluded = [], [], []
    for ordinal, a, b, t, end in rows(raw):
        counts["raw_ticks"] += 1
        if t + 10 <= end:
            continue
        counts["raw_positives"] += 1
        failures = coverage(depth, fs, on, off, faults, a - 1, max(b, t + 10))
        if failures:
            excluded.append([ordinal, failures])
            continue
        counts["covered"] += 1
        z0, z1, z2 = depth[np.rint(np.array([t - 20, t - 10, t]) * fs).astype(int)]
        loss = min(z0 - z1, z1 - z2)
        cue = [(start, finish) for start, finish in listings if t - 60 <= start <= t]
        if cue:
            counts["listed_start"] += 1
        if any(finish <= t for _, finish in cue):
            counts["listed_end"] += 1
        if t == end:
            counts["ties"] += 1
            misses.append([ordinal, "tie"])
            continue
        lead.append(end - t)
        counts["untied"] += 1
        if loss >= 3:
            counts["underway_3"] += 1
            if cue:
                counts["underway_listed_start"] += 1
            if any(finish <= t for _, finish in cue):
                counts["underway_listed_end"] += 1
        else:
            misses.append([ordinal, "no qualifying prior climb"])
        if loss >= 5:
            counts["underway_5"] += 1
    for key in ("raw_ticks", "raw_positives", "covered", "ties", "untied", "underway_3", "underway_5",
                "listed_start", "listed_end", "underway_listed_start", "underway_listed_end"):
        counts.setdefault(key, 0)
    return dict(date=FILES[tag], parent_overlap=tag in OVERLAP, counts=dict(counts),
                leads=sorted(Counter(lead).items()), excluded=excluded, misses=misses)


def control():
    time = np.arange(611)
    shared = [(0, 0), (69, 0), (70, 10), (260, 200), (360, 181),
              (370, 171), (380, 161), (381, 159), (390, 150)]
    endings = [[(480, 0)], [(480, 170), (600, 0)]]
    curves = [np.interp(time, *zip(*(shared + rest))) for rest in endings]
    if not np.array_equal(curves[0][:391], curves[1][:391]):
        raise AssertionError("Control trajectories differ through issue + 10 seconds")
    labels = []
    for curve in curves:
        [(_, _, _, t, end)] = [row for row in rows(curve) if row[-2] == 380]
        labels.append(int(t + 10 > end))
    return labels


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--s06", type=Path, required=True)
    parser.add_argument("--retag", type=Path, required=True)
    args = parser.parse_args()
    listings = read_listings(args.retag)
    tags = {record[0]: tag_result(*record, listings[record[0]]) for record in depth_inputs(args.s06)}
    print(json.dumps({"control_labels": control(), "tags": tags}, indent=2))


if __name__ == "__main__":
    main()
