"""W02. Score first-call forecasts against movement and a within-tag null.

No packages needed to use the 45 derived decisions. To reconstruct their values
from primary sources, specify --dialogues and --tags together (NumPy and SciPy).
The row manifest fixes the original sample, including the errors.
"""
import argparse
import csv
from collections import Counter, defaultdict
from itertools import product
from math import comb, floor
from pathlib import Path
from runpy import run_path
from statistics import mean

HERE = Path(__file__).resolve().parent


def grouped(items, key):
    groups = defaultdict(list)
    for row in items:
        groups[row[key]].append(row)
    return groups


def reconstruct(rows, dialogues, tags):
    # Resolve the shared checker locally even under isolated Python (-I).
    verify = run_path(str(HERE / "check_inputs.py"))["verify"]
    verify("S01/sperm-whale-dialogues.csv", dialogues)
    deployments = grouped(rows, "tag")
    paths = {}
    for tag, group in deployments.items():
        year = group[0]["date"][2:4]
        path = tags / f"sw{year}_{tag[2:]}prh10.mat"
        verify(f"S06/{path.name}", path)
        paths[tag] = path

    import numpy as np
    from scipy.io import loadmat
    from scipy.ndimage import median_filter

    with dialogues.open(encoding="utf-8-sig", newline="") as stream:
        calls = dict(enumerate(csv.DictReader(stream), start=2))
    # Suspected tag release times in file seconds. Stop 30 s before each flag.
    flags = {"sw061b": 26830, "sw078a": 35600, "sw085a": 34260, "sw090b": 32485,
             "sw106a": 30655, "sw106b": 32175, "sw114b": 23390,
             "sw119a": 33470, "sw119b": 31620}
    for tag, group in deployments.items():
        data = loadmat(paths[tag], squeeze_me=True, variable_names=["p", "fs"])
        if data["fs"] != 10:
            raise ValueError(f"{tag}: expected 10 Hz pressure")
        raw = np.asarray(data["p"], dtype=float)
        if tag in flags:
            raw = raw[:10 * (flags[tag] - 30)]
        if raw.ndim != 1 or not np.isfinite(raw).all():
            raise ValueError(f"{tag}: invalid pressure data")
        raw[0] = raw[1]  # remove the filter transient
        # The centered median at i-2 uses the five observations ending at i.
        depth = np.roll(median_filter(raw, 5, mode="nearest"), 2)
        depth[:4] = np.nan
        for row in group:
            number = int(row["dialogue_row"])
            call = calls[number]
            if call["Whale"] != "1" or call["REC"][:6] != tag or int(call["nClicks"]) < 5:
                raise ValueError(f"Check source attribution for row {number}")
            t = float(call["TsTo"])
            span = sum(float(call[f"ICI{k}"]) for k in range(1, 5))
            fifth = floor(10 * (t + span))
            if not (depth[fifth] > 10 and fifth + 12050 <= len(depth)):
                raise ValueError(f"Insufficient depth or coverage at row {number}")
            speed = (depth[round((t-1)*10)] - depth[round((t-6)*10)]) / 5
            # A visit starts at the first of 50 consecutive samples at <=10 m.
            near = depth[fifth:fifth+12050] <= 10
            visits = np.convolve(near.astype(int), np.ones(50, dtype=int), "valid") == 50
            measured = (span < .5, speed >= .9, not visits[:12000].any())
            if tuple(map(int, measured)) != tuple(row[k] for k in ("fast", "descending", "away")):
                raise ValueError(f"Different decision at row {number}: {measured}")
    print(f"Reconstructed all {len(rows)} selected events from the original files.")


def report(rows):
    # Under a within-tag shuffle, overlap between fast labels and long trips
    # follows a hypergeometric distribution. Convolve the exact tag counts.
    distribution = Counter({0: 1})
    by_date = defaultdict(float)
    for group in grouped(rows, "tag").values():
        n = len(group)
        fast = sum(r["fast"] for r in group)
        away = sum(r["away"] for r in group)
        ways = Counter()
        for both in range(max(0, away + fast - n), min(fast, away) + 1):
            score = n - fast - away + 2 * both
            ways[score] = comb(away, both) * comb(n - away, fast - both)
        updated = Counter()
        for a, x in distribution.items():
            for b, y in ways.items():
                updated[a + b] += x * y
        distribution = updated
        observed = sum(row["fast"] == row["away"] for row in group)
        by_date[group[0]["date"]] += observed - sum(k*v for k, v in ways.items()) / ways.total()

    total = distribution.total()
    expected = sum(k*v for k, v in distribution.items()) / total
    sound = sum(r["fast"] == r["away"] for r in rows)
    movement = sum(r["descending"] == r["away"] for r in rows)
    different = [r for r in rows if r["fast"] != r["descending"]]
    better = sum(r["fast"] == r["away"] for r in different)
    print(f"{len(rows)} trips on {len(by_date)} dates from {len(grouped(rows, 'tag'))} tags")
    for flag, label in ((1, "fast"), (0, "slower")):
        subset = [r["away"] for r in rows if r["fast"] == flag]
        print(f"  {label}: {sum(subset)}/{len(subset)} away at least 20 min")
    print(f"Correct: sound {sound}, earlier descent {movement}, within-tag expectation {expected:.2f}")
    print(f"Disagreements: {len(different)}, sound wins {better}, movement wins {len(different)-better}")
    print(f"Assignments reaching {sound}: {sum(v for k, v in distribution.items() if k >= sound)}/{total}")
    # Reversing entire date effects preserves the clustering within each day.
    dates = grouped(rows, "date")
    gain = [s / len(dates[d]) for d, s in by_date.items() if abs(s) > 1e-9]
    flipped = [mean(s * g for s, g in zip(signs, gain)) for signs in product([-1, 1], repeat=len(gain))]
    print(f"Whole-date sign flips as favorable: {sum(v >= mean(gain)-1e-9 for v in flipped)}/{len(flipped)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dialogues", type=Path)
    parser.add_argument("--tags", type=Path)
    args = parser.parse_args()
    if bool(args.dialogues) != bool(args.tags):
        parser.error("Use --dialogues and --tags together")
    with (HERE / "dive-events.csv").open(newline="", encoding="utf-8") as handle:
        events = list(csv.DictReader(handle))
    for event in events:
        for field in ("fast", "descending", "away"):
            event[field] = int(event[field])
    if args.tags:
        try:
            reconstruct(events, args.dialogues, args.tags)
        except ValueError as exc:
            parser.error(str(exc))
    report(events)
