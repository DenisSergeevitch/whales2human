"""Independently recompute T-3000's score and coverage from private locators."""

import argparse
from collections import Counter, defaultdict
import csv
import io
import json
import math
from pathlib import Path
import subprocess


BASE = "8f90e2d502a94403471a2b97830e937c86f29dc1"
NAMES = ("binary", "cross", "given", "joint")


def score(actual, before, after):
    if actual == 0:
        before, after = 1 - before, 1 - after
    return math.log2(after) - math.log2(before)


def recount(row):
    h = int(float(row["H"]))
    d = int(float(row["D"]))
    assert d <= h
    h0, h1, r0, r1 = (float(row[key]) for key in ("h0", "h1", "r0", "r1"))
    cross = score(h, h0, h1)
    given = score(d, r0, r1) if h else 0.0
    return score(d, h0 * r0, h1 * r1), cross, given, cross + given


def weighting(keys, values):
    group_dates = defaultdict(set)
    date_tags = defaultdict(set)
    tag_periods = defaultdict(set)
    tag_ticks = Counter()
    period_ticks = Counter()
    for key in keys:
        group, date, tag, segment, returned = key
        group_dates[group].add(date)
        date_tags[date].add(tag)
        tag_periods[tag].add((segment, returned))
        tag_ticks[tag] += 1
        period_ticks[key] += 1

    def divisors(key):
        group, date, tag, _, _ = key
        outer = len(group_dates) * len(group_dates[group]) * len(date_tags[date])
        return outer * tag_ticks[tag], outer * len(tag_periods[tag]) * period_ticks[key]

    divisors_by_key = {key: divisors(key) for key in period_ticks}
    outputs = []
    for basis in (0, 1):
        assert abs(math.fsum(1 / divisors_by_key[key][basis] for key in keys) - 1) < 1e-12
        outputs.append(dict(zip(NAMES, [
            1000 * math.fsum(value[i] / divisors_by_key[key][basis]
                             for key, value in zip(keys, values))
            for i in range(len(NAMES))
        ])))
    weighted_periods = defaultdict(list)
    for key, value in zip(keys, values):
        weighted_periods[key].append(1000 * value[3] / divisors_by_key[key][0])
    largest = min(weighted_periods, key=lambda key: (
        -abs(math.fsum(weighted_periods[key])), key[2], key[3], key[4],
    ))
    return dict(zip(("tick", "period"), outputs)), largest


def synthetic_checks():
    a = ("g", "d", "t", 0, 300)
    b = ("g", "d", "t", 0, 400)
    gains = [(0, 1, 0, 1)] * 3 + [(0, -2, 0, -2)]
    result, _ = weighting([a, a, a, b], gains)
    assert result["tick"]["joint"] == 250 and result["period"]["joint"] == -500
    result, _ = weighting([a, b], gains[2:])
    assert result["tick"] == result["period"]


def independently_check_sensors(rows, root, retag):
    from scipy.io import loadmat

    manifests = ("next-move", "next-move-again")
    files = {}
    for folder in manifests:
        raw = subprocess.check_output(
            ["git", "show", f"{BASE}:experiments/{folder}/inputs.sha256"], text=True,
        )
        for line in raw.splitlines():
            _, path = line.split()
            if path.endswith(".mat") and Path(path).name[:9] not in ("sw15_061c", "sw16_133b"):
                files[Path(path).name[:9]] = root / path
    raw = subprocess.check_output(
        ["git", "show", f"{BASE}:experiments/behaviour-labels/deployments.csv"], text=True,
    )
    inventory = {r["tag"]: r for r in csv.DictReader(io.StringIO(raw))}
    with retag.open(newline="", encoding="utf-8-sig") as handle:
        original_calls = defaultdict(list)
        for call in csv.DictReader(handle):
            if call["TsTo"] and call["Duration"]:
                original_calls[call["Tag"]].append((float(call["TsTo"]), float(call["Duration"])))

    def runs(depth):
        first = None
        for i, value in enumerate(depth):
            if value >= 10:
                if first is None:
                    first = i
            elif first is not None:
                yield first, i
                first = None
        if first is not None:
            yield first, len(depth)

    located = {}
    for tag, path in sorted(files.items()):
        mat = loadmat(path, variable_names=["fs", "p"])
        raw_depth, fs = mat["p"].ravel(), float(mat["fs"].item())
        z = [float(raw_depth[round(t * fs)]) for t in range(int((len(raw_depth) - 1) / fs))]
        boundaries = [int(inventory[tag]["on_whale_s"])]
        if tag == "sw15_091a":
            boundaries.append(6433)
        end = int(inventory[tag]["off_whale_s"])
        boundaries.append(min(end, 16346) if tag == "sw15_078c" else end)
        for start, stop in zip(boundaries, boundaries[1:]):
            depth = z[start:stop]
            excursions = list(runs(depth))
            crossings = {a: max(depth[a:min(b, a + 601)]) for a, b in excursions if a > 0}
            returns = [
                b for a, b in excursions
                if a > 60 and b < len(depth) and max(depth[a:b]) >= 200
            ]
            ends = [(onset - start) + duration for onset, duration
                    in original_calls["sw" + tag[-4:]]]
            for b, next_b in zip(returns, returns[1:] + [len(depth)]):
                for t in range(b + 60, min(b + 2400, next_b - 1) + 1, 10):
                    if t < 300 or depth[t - 1] >= 10:
                        continue
                    cue = any(0 <= e < len(depth) and t - 61 < e <= t - 1 for e in ends)
                    labels = None
                    if t + 609 < len(depth):
                        peaks = [crossings[a] for a in range(t, t + 10) if a in crossings]
                        labels = bool(peaks), any(peak >= 200 for peak in peaks)
                    key = tag, start, t + start
                    if key in located:
                        raise ValueError("Duplicate independent issued key")
                    located[key] = b + start, cue, labels

    exported = {}
    for row in rows:
        key = row["tag"], int(row["segment"]), int(row["t"])
        labels = (bool(float(row["H"])), bool(float(row["D"]))) if row["D"] else None
        exported[key] = int(row["returned"]), row["cue"] == "True", labels
    if located != exported:
        fail = sorted(key for key in located.keys() | exported.keys()
                      if located.get(key) != exported.get(key))
        raise ValueError(f"Coverage differs on {len(fail)} keys, first {fail[:5]}")
    return len(located)


def compare(expected, observed):
    for basis, vector in expected.items():
        for label, value in vector.items():
            if abs(value - observed[basis][label]) > 1e-10:
                raise ValueError(f"Score disagreement: {basis} {label}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("private_scores", type=Path)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--input-root", type=Path)
    parser.add_argument("--retag", type=Path)
    args = parser.parse_args()
    if bool(args.input_root) != bool(args.retag):
        parser.error("--input-root and --retag must be supplied together")
    synthetic_checks()
    with args.private_scores.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    locator_count = (
        independently_check_sensors(rows, args.input_root, args.retag)
        if args.input_root else None
    )
    key_rows = [row for row in rows if row["D"]]
    keys = [tuple(row[k] for k in ("group", "date", "tag")) +
            (int(row["segment"]), int(row["returned"])) for row in key_rows]
    values = [recount(row) for row in key_rows]
    scores, largest = weighting(keys, values)
    if args.report:
        original = json.loads(args.report.read_text(encoding="utf-8-sig"))
        compare(scores, original)
        if (len(rows), len(keys)) != (original["issued"], original["followed"]):
            raise ValueError("Issued/followed count differs")
        groups = sorted({key[0] for key in keys})
        for group in groups:
            group_rows = [(k, v) for k, v in zip(keys, values) if k[0] == group]
            group_scores, _ = weighting(*map(list, zip(*group_rows)))
            compare(group_scores, {basis: original["groups"][basis][group] for basis in scores})
        for omitted, expected in [(largest, original["minus_top_period"])]:
            fixed = [(k, v) for k, v in zip(keys, values) if k != omitted]
            observed, _ = weighting(*map(list, zip(*fixed)))
            compare(observed, expected)
        for group in groups:
            fixed = [(k, v) for k, v in zip(keys, values) if k[0] != group]
            observed, _ = weighting(*map(list, zip(*fixed)))
            compare(observed, original["minus_group"][group])
    print(json.dumps(dict(issued=len(rows), scored=len(keys), coverage_verified=locator_count,
                          equal_periods=len(set(keys)), **scores), indent=2))


if __name__ == "__main__":
    main()
