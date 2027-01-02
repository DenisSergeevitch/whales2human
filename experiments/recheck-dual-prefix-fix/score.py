"""Score the frozen S-GOC audit from pressure and prefix-only GPS fixes."""
import argparse
import csv
import hashlib
import io
import itertools
import json
import math
import os
import random
from array import array
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from zipfile import ZipFile

# The analysis is single-threaded even on hosts with threaded NumPy builds.
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np

GROUPS = (
    ("march", ("4400837", "4405841", "4405843", "4405963")),
    ("april", ("4400829", "4405883", "4405910", "4405922")),
    ("2008-4700837", ("4700837",)),
    ("2008-4810843", ("4810843",)),
)
TAGS = {tag for _, members in GROUPS for tag in members}
PINS = {
    "accessory.csv.zip": "6189e85a2c33d2a70dde7e7e1666cbbc0c2d52c9218fcbd075e5893dce0fc36c",
    "gps.csv": "93ee6299297c776ac23ef01387987d533bf3ec8a4d11cb5d6f213a1d0dd57599",
}
STEP = 300_000
BLOCK = 21_600_000
SHIFTS = (-120, -60, 0, 60, 120)
EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)


def stamp(text):
    dt = datetime.fromisoformat(text)
    delta = (dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt) - EPOCH
    return (delta.days * 86400 + delta.seconds) * 1000 + delta.microseconds // 1000


def number(text):
    try:
        return float(text)
    except (TypeError, ValueError):
        return math.nan


def verify_inputs(root):
    for name, pin in PINS.items():
        with (root / name).open("rb") as source:
            if hashlib.file_digest(source, "sha256").hexdigest() != pin:
                raise ValueError(f"Input hash mismatch: {name}")


def read_pressure(root):
    traces = {tag: (array("q"), array("d")) for tag in TAGS}
    devices = defaultdict(set)
    with ZipFile(root / "accessory.csv.zip") as archive:
        member, = [name for name in archive.namelist()
                   if name.endswith("-accessory.csv") and not name.startswith("__MACOSX/")]
        with io.TextIOWrapper(archive.open(member), encoding="utf-8-sig", newline="") as src:
            reader = csv.reader(src)
            header = next(reader)
            columns = [header.index(key) for key in (
                "individual-local-identifier", "tag-local-identifier", "timestamp",
                "bar:barometric-depth")]
            for row in reader:
                tag, device, timestamp, depth = (row[i] for i in columns)
                ts, zs = traces[tag]
                devices[tag].add(device)
                ts.append(stamp(timestamp))
                zs.append(-number(depth))

    diagnostics = {}
    for tag, (times, depths) in traces.items():
        times, depths = np.asarray(times), np.asarray(depths)
        order = np.argsort(times, kind="stable")
        times, depths = times[order], depths[order]
        same = np.diff(times) == 0
        duplicate = np.r_[same, False] | np.r_[False, same]
        finite = np.isfinite(depths)
        keep = ~duplicate & finite
        traces[tag] = (times[keep], depths[keep])
        diagnostics[tag] = {
            "duplicate_rows": int(duplicate.sum()),
            "nonfinite_rows": int((~finite).sum()),
            "identity_ambiguous": len(devices[tag]) != 1 or "" in devices[tag],
        }
    return traces, devices, diagnostics


def read_gps(root, devices):
    fixes = {tag: set() for tag in TAGS}
    rejected = Counter()
    with (root / "gps.csv").open(encoding="utf-8-sig", newline="") as src:
        for row in csv.DictReader(src):
            tag = row["individual-local-identifier"]
            if tag not in TAGS:
                rejected["nonpressure_tag"] += 1
                continue
            if devices[tag] != {row["tag-local-identifier"]} or "" in devices[tag]:
                rejected["identity"] += 1
                continue
            if row["visible"].lower() != "true":
                rejected["invisible"] += 1
                continue
            if row["manually-marked-outlier"].lower() == "true":
                rejected["outlier"] += 1
                continue
            satellites, latitude, longitude = (number(row[key]) for key in
                                                ("gps:satellite-count", "location-lat", "location-long"))
            if not math.isfinite(satellites) or satellites < 5:
                rejected["satellites"] += 1
                continue
            if not math.isfinite(latitude) or not math.isfinite(longitude):
                rejected["coordinate_validity"] += 1
                continue
            timestamp = stamp(row["timestamp"])
            rejected["duplicate_timestamp"] += int(timestamp in fixes[tag])
            fixes[tag].add(timestamp)
    return {tag: np.array(sorted(values), dtype=np.int64) for tag, values in fixes.items()}, rejected


def classify(trace, fixes, cutoff, shift, identity_ambiguous):
    times, depths = trace
    low = depths < 10
    gaps = np.diff(times) != 1000
    span_start = np.r_[0, np.flatnonzero(gaps) + 1]
    span_end = np.r_[span_start[1:], len(times)]
    start = np.r_[0, np.flatnonzero(gaps | (low[1:] != low[:-1])) + 1]
    end = np.r_[start[1:], len(times)]
    peaks = np.maximum.reduceat(depths, start)
    deep = ~low[start]
    began_shallow = np.r_[False, low[start[:-1]] & (times[start[1:]] - times[start[1:] - 1] == 1000)]
    from_shallow = deep & began_shallow
    sustained = times[start[from_shallow & (end - start >= 30)]]
    crossing = times[start[from_shallow]]
    previous_dive = np.r_[False, (from_shallow & (peaks >= 200))[:-1]]
    previous_dive &= low[start]
    previous_dive &= np.r_[False, times[start[1:]] - times[start[1:] - 1] == 1000]
    offset = 1000 * shift
    earliest = max(int(times[0]) + offset, cutoff)
    first = (earliest + STEP - 1) // STEP * STEP
    grid = np.arange(first, int(times[-1]) + offset + 1, STEP, dtype=np.int64)
    table = {}
    for t in grid:
        local = t - offset
        index = int(np.searchsorted(times, local))
        if index == len(times) or times[index] != local:
            table[int(t)] = ["coverage"]
            continue
        span = int(np.searchsorted(span_start, index, side="right")) - 1
        if index - span_start[span] < 29 or span_end[span] - index <= 330:
            table[int(t)] = ["coverage"]
            continue
        segment = int(np.searchsorted(start, index, side="right")) - 1
        if not low[index] or index - start[segment] < 29:
            table[int(t)] = ["shallow"]
            continue
        if not previous_dive[segment]:
            table[int(t)] = ["history"]
            continue
        if identity_ambiguous:
            table[int(t)] = ["identity"]
            continue
        age = local - times[start[segment]]
        fix_index = int(np.searchsorted(fixes, local)) - 1
        fix = fix_index >= 0 and fixes[fix_index] >= max(local - STEP, local - age)
        end_index = int(np.searchsorted(sustained, local, side="right"))
        exit_flag = end_index < len(sustained) and sustained[end_index] <= local + STEP
        start_index = int(np.searchsorted(crossing, local, side="right"))
        short = not exit_flag and start_index < len(crossing) and crossing[start_index] <= local + STEP
        table[int(t)] = ["ok", int(age >= STEP), int(fix), int(exit_flag), int(short)]
    return table


def build_cases(traces, fixes, diagnostics):
    singles = {}
    pairs = {str(shift): {} for shift in SHIFTS}
    for group, members in GROUPS:
        cutoff = max(int(traces[tag][0][0]) for tag in members) + 10_800_000
        by_tag = {}
        for tag in members:
            for shift in SHIFTS if len(members) > 1 else (0,):
                by_tag[tag, shift] = classify(traces[tag], fixes[tag], cutoff, shift,
                                              diagnostics[tag]["identity_ambiguous"])
            singles[tag] = [[t, *row] for t, row in by_tag[tag, 0].items()]
        for first, second in itertools.combinations(members, 2):
            key = "/".join((group, first, second))
            for shift in SHIFTS:
                a, b = by_tag[first, 0], by_tag[second, shift]
                pairs[str(shift)][key] = [[t, a[t], b[t]] for t in sorted(a.keys() & b.keys())]
    return {"singles": singles, "pairs": pairs}


def pair_rows(pair_cases):
    for key, cases in pair_cases.items():
        group, first, second = key.split("/")
        for t, a, b in cases:
            if a[0] == b[0] == "ok":
                yield (group, key, t // BLOCK, a[1], b[1]), a[2] + b[2], (a[3], b[3], a[3] * b[3])


def single_rows(single_cases):
    for group, members in GROUPS:
        for tag in members:
            for t, status, *attributes in single_cases[tag]:
                if status == "ok":
                    age, fix, exit_flag, _ = attributes
                    yield (group, tag, t // BLOCK, age), fix, (exit_flag,)


def fraction(numerator, denominator):
    return numerator / denominator if denominator else None


def summarize(rows, threshold):
    strata = defaultdict(lambda: [[], []])
    raw = defaultdict(list)
    for key, visibility, outcomes in rows:
        strata[key][visibility == threshold].append(outcomes)
        raw[visibility].append(outcomes[-1])
    block_stats = defaultdict(lambda: [0, 0, 0.0, 0.0])
    kept_by_unit = Counter()
    weighted = [[0.0] * 4, [0.0] * 4]
    for key, (other, visible) in sorted(strata.items()):
        if min(len(other), len(visible)) < 2:
            continue
        weight = len(visible)
        info = block_stats[key[0], key[2]]
        info[0] += len(other)
        info[1] += weight
        kept_by_unit[key[1]] += weight
        for side, group_rows in enumerate((other, visible)):
            rates = [sum(column) / len(group_rows) for column in zip(*group_rows)]
            info[2 + side] += weight * rates[-1]
            if threshold == 2:
                rates.append(rates[2] - rates[0] * rates[1])
            for index, rate in enumerate(rates):
                weighted[side][index] += weight * rate
    n0 = sum(info[0] for info in block_stats.values())
    n1 = sum(info[1] for info in block_stats.values())
    rates = [fraction(sum(info[i] for info in block_stats.values()), n1) for i in (2, 3)]
    return {
        "raw": {str(visibility): [len(cases), sum(cases)] for visibility, cases in sorted(raw.items())},
        "supported": [n0, n1, len(block_stats)],
        "supported_by_unit": dict(kept_by_unit),
        "standardized": rates,
        "delta": rates[1] - rates[0] if n1 else None,
        "marginals_joint_excess": [[fraction(value, n1) for value in side] for side in weighted]
        if threshold == 2 else None,
        "blocks": [[group, block, *info] for (group, block), info in sorted(block_stats.items())],
    }


def interval(report):
    if not report["blocks"]:
        return None
    groups = defaultdict(list)
    for group, _, _, weight, other, exposed in report["blocks"]:
        groups[group].append((weight, exposed - other))
    rng = random.Random(981226)
    draws = []
    for _ in range(10_000):
        total = weight = 0
        for blocks in groups.values():
            for _ in blocks:
                n, delta = blocks[rng.randrange(len(blocks))]
                total += delta
                weight += n
        draws.append(total / weight)
    draws.sort()
    return [draws[249] + .975 * (draws[250] - draws[249]),
            draws[9749] + .025 * (draws[9750] - draws[9749])]


def clock_audit(cases):
    panels = cases["pairs"]
    nominal = panels["0"]
    strict = {}
    changes = {}
    for key, grid in nominal.items():
        matches = {t: (a, b) for t, a, b in grid if a[0] == b[0] == "ok"}
        stable = set(matches)
        for shift in SHIFTS:
            if shift == 0:
                continue
            counter = changes.setdefault(str(shift), Counter())
            comparison = {t: (a, b) for t, a, b in panels[str(shift)][key]
                          if a[0] == b[0] == "ok"}
            counter["lost"] += len(matches.keys() - comparison.keys())
            counter["new"] += len(comparison.keys() - matches.keys())
            for t in matches.keys() & comparison.keys():
                a, b = matches[t], comparison[t]
                age, observed, exit_flag = [any(x[i] != y[i] for x, y in zip(a, b))
                                             for i in (1, 2, 3)]
                counter["age"] += age
                counter["gps"] += observed
                counter["exit"] += exit_flag
                if age or observed or exit_flag:
                    stable.discard(t)
            stable &= comparison.keys()
        strict[key] = [[t, *matches[t]] for t in sorted(stable)]
    return strict, changes


def report(cases, strict, changes):
    panels = cases["pairs"]
    nominal = panels["0"]
    rows = list(pair_rows(nominal))
    pair_scores = {name: summarize(pair_rows(panel), 2) for name, panel in panels.items()}
    pair_scores["stable"] = summarize(pair_rows(strict), 2)
    for name in ("0", "stable"):
        pair_scores[name]["interval"] = interval(pair_scores[name])
    pair_scores["omit_suspect"] = summarize((r for r in rows
                                            if not r[0][1].endswith("/4405841/4405963")), 2)
    blocks = pair_scores["0"]["blocks"]
    if blocks:
        largest = min(blocks, key=lambda b: (-b[3], b[1], b[0]))
        pair_scores["omit_largest_block"] = summarize(
            (r for r in rows if (r[0][0], r[0][2]) != (largest[0], largest[1])), 2)
    for group, _ in GROUPS[:2]:
        pair_scores[group] = summarize((r for r in rows if r[0][0] == group), 2)
    counts = {}
    for key, grid in nominal.items():
        status = Counter("/".join((a[0], b[0])) for _, a, b in grid)
        counts[key] = {"status": status, "score": summarize(pair_rows({key: grid}), 2)["raw"]}
    calibration = list(single_rows(cases["singles"]))
    single_scores = {"all": summarize(calibration, 1)}
    for group, members in GROUPS:
        single_scores[group] = summarize((r for r in calibration if r[0][0] == group), 1)
        for tag in members:
            single_scores[tag] = summarize((r for r in calibration if r[0][1] == tag), 1)
            single_scores[tag]["status"] = Counter(row[1] for row in cases["singles"][tag])
            single_scores[tag]["short_only"] = sum(row[-1] for row in cases["singles"][tag]
                                                   if row[1] == "ok")
    weights = single_scores["all"]["supported_by_unit"]
    if weights:
        dominant = min(weights, key=lambda tag: (-weights[tag], int(tag)))
        single_scores["omit_largest_tag"] = summarize(
            (r for r in calibration if r[0][1] != dominant), 1)
        single_scores["omit_largest_tag"]["tag"] = dominant
    return {"paired": pair_scores, "dyads": counts, "calibration": single_scores,
            "clock_changes": changes}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("ledger", nargs="?", type=Path)
    parser.add_argument("--cases", type=Path)
    parser.add_argument("--coverage-only", action="store_true")
    args = parser.parse_args()
    if args.ledger and args.cases:
        parser.error("Choose either the positional ledger or --cases.")
    verify_inputs(args.input_dir)
    traces, identities, pressure_checks = read_pressure(args.input_dir)
    fixes, gps_checks = read_gps(args.input_dir, identities)
    cases = build_cases(traces, fixes, pressure_checks)
    strict, changes = clock_audit(cases)
    if args.coverage_only:
        counts = {}
        for key, panel in {**cases["pairs"], "stable": strict}.items():
            visibility = Counter(level for _, level, _ in pair_rows(panel))
            # Pass a dummy outcome so coverage output contains no exit information.
            summary = summarize(((stratum, level, (0, 0, 0))
                                 for stratum, level, _ in pair_rows(panel)), 2)
            counts[key] = {"pressure_risk": sum(visibility.values()), "fixes": visibility,
                           "supported_other_dual_blocks": summary["supported"]}
        print(json.dumps(counts, sort_keys=True))
        return
    result = report(cases, strict, changes)
    result.update(pressure_checks=pressure_checks, gps_checks=gps_checks)
    output = args.cases or args.ledger
    if output:
        output.write_text(json.dumps({"cases": cases, "report": result}, separators=(",", ":")) + "\n",
                          encoding="utf-8")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
