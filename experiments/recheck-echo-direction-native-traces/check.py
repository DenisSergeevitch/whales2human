"""Independently reconstruct native-cell membership and direction scores."""
import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
import json
import math
import os
from pathlib import Path
from statistics import median

for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

from scipy.io import loadmat

RELEASE = (
    ("data", "whale", "8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004"),
    ("dive", "diving", "64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6"),
    ("echo", "echo", "e1791fb944c9d9a43f5f69e8ca1170c90b968d3aaaafaff5a23a40b6cbe2ebcf"),
)


def sign(value):
    return (value > 0) - (value < 0)


def pressure_clock(dive):
    points = [(dive.dive_start + i / dive.depth_fs, float(z), i)
              for i, z in enumerate(dive.depth_data) if math.isfinite(z)]
    times = [x for x, _, _ in points]

    def sample(t):
        i = bisect_left(times, t)
        if i < len(points) and times[i] == t:
            return points[i][1], False
        if i == 0 or i == len(points):
            return None, False
        t0, z0, n0 = points[i - 1]
        t1, z1, n1 = points[i]
        return z0 + (z1 - z0) / (t1 - t0) * (t - t0), n1 != n0 + 1

    return sample


def audit(directory):
    records = []
    for filename, field, digest in RELEASE:
        source = directory / f"sw17_196a_{filename}.mat"
        if sha256(source.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Wrong input digest: {source.name}")
        structure = loadmat(source, squeeze_me=True, struct_as_record=False)[field]
        if len(structure) != 27:
            raise ValueError(f"Expected 27 records in {source.name}")
        records.append(structure)
    cases = []
    exclusions = defaultdict(Counter)
    for number, (whale, dive, echo) in enumerate(zip(*records), 1):
        if not (whale.dive_no == echo.dive_no == number and dive.name == "sw17_196a"):
            raise ValueError(f"Tag or dive mismatch in record {number}")
        if whale.CLclean.tolist() != echo.CLclean.tolist():
            raise ValueError(f"Click clock mismatch in record {number}")
        sample = pressure_clock(dive)
        for label, multiplier in (("surface", 750), ("bottom", -750)):
            vector = getattr(echo, label)
            counts = exclusions[label]
            collated = []
            for cell, trace in enumerate(vector if hasattr(vector, "__iter__") else [vector]):
                shape = getattr(trace, "shape", ())
                if 0 in shape:
                    counts["empty_entries"] += 1
                    continue
                if len(shape) != 2 or shape[1] != 3:
                    counts["invalid_shape_entries"] += 1
                    continue
                counts["native_cells"] += 1
                for row, (t, delay, _) in enumerate(trace.tolist()):
                    if not (math.isfinite(t) and math.isfinite(delay) and delay >= 0):
                        raise ValueError(f"Invalid mark in {label} dive {number}, cell {cell}")
                    collated.append((t, delay, cell, row))
            if not collated:
                counts["dives_without_marks"] += 1
                continue
            collated.sort(key=lambda mark: mark[0])
            first = collated[0][0]
            block = 0
            offset = 0
            prior = None
            while (start := first + 30 * block) < collated[-1][0]:
                counts["candidate_blocks"] += 1
                stop = offset
                while stop < len(collated) and collated[stop][0] < start + 30:
                    stop += 1
                marks = collated[offset:stop]
                offset = stop
                index, block = block, block + 1
                preceding, prior = prior, None
                if len(marks) < 8:
                    counts["too_few_marks"] += 1
                    continue
                span = marks[-1][0] - marks[0][0]
                if span < 10:
                    counts["short_span"] += 1
                    continue
                lookup = [sample(t) for t, *_ in marks]
                if any(z is None for z, _ in lookup):
                    counts["pressure_uncovered"] += 1
                    continue
                pressure = []
                within, across = [], []
                within_cells = Counter()
                long_cells = set()
                within_endpoints = set()
                short_n = short_moving = short_correct = ties = 0
                short_misses = []
                for i, j in combinations(range(len(marks)), 2):
                    t0, d0, c0, _ = marks[i]
                    t1, d1, c1, _ = marks[j]
                    if t1 == t0:
                        ties += 1
                        continue
                    elapsed = t1 - t0
                    movement = (lookup[j][0] - lookup[i][0]) / elapsed
                    drift = multiplier * (d1 - d0) / elapsed
                    if elapsed > span / 4:
                        pressure.append(movement)
                        long_cells.update((c0, c1))
                        if c0 == c1:
                            within.append(drift)
                            within_cells[c0] += 1
                            within_endpoints.update((i, j))
                        else:
                            across.append(drift)
                    elif c0 == c1:
                        short_n += 1
                        if abs(movement) >= 0.3:
                            short_moving += 1
                            if sign(movement) == sign(drift):
                                short_correct += 1
                            else:
                                short_misses.append([i, j])
                reference = median(pressure)
                if abs(reference) < 0.3:
                    counts["slow_pressure"] += 1
                    continue
                prior = sign(reference)
                cases.append({
                    "dive": number, "label": label, "block": index, "target": prior,
                    "pooled": sign(median(within + across)),
                    "within": sign(median(within)) if within else None,
                    "across": sign(median(across)) if across else None, "previous": preceding,
                    "pairs": [len(pressure), len(within), len(across)],
                    "within_cells": [list(pair) for pair in sorted(within_cells.items())],
                    "long_cells": len(long_cells), "ties": ties,
                    "bridged": any(bridged for _, bridged in lookup),
                    "short": [short_n, short_moving, short_correct], "short_misses": short_misses,
                    "locators": [[cell, row] for _, _, cell, row in marks],
                    "within_endpoint_count": len(within_endpoints),
                    "readout_time": max(t + delay for t, delay, _, _ in marks),
                })
    return cases, dict(exclusions)


def compare(cases, name, method, eligibility):
    subset = [case for case in cases if all(case[key] is not None for key in eligibility)]
    groups = defaultdict(list)
    correct = {}
    for key in (name, method):
        hits = sum(case[key] == case["target"] for case in subset)
        abstain = sum(case[key] == 0 for case in subset)
        correct[key] = [hits, len(subset) - hits - abstain, abstain]
    for case in subset:
        groups[case["dive"]].append(
            (case[name] == case["target"]) - (case[method] == case["target"])
        )
    effects = {dive: sum(values) / len(values) for dive, values in groups.items()}
    deletion = [sum(v for key, v in effects.items() if key != dive) / (len(effects) - 1)
                for dive in effects] if len(effects) > 1 else []
    return {
        "blocks": len(subset), "dives": len(effects), "correct_incorrect_abstain": correct,
        "first_minus_second": {
            "pooled": (correct[name][0] - correct[method][0]) / len(subset) if subset else None,
            "equal_dive": sum(effects.values()) / len(effects) if effects else None,
            "deletion_range": [min(deletion), max(deletion)] if deletion else None,
        },
    }


def summarise(rows):
    report = {}
    for label in ("surface", "bottom"):
        for direction, name in ((1, "diving"), (-1, "rising")):
            cases = [row for row in rows if row["label"] == label and row["target"] == direction]
            groups = defaultdict(list)
            dives = defaultdict(Counter)
            for row in cases:
                coverage = {
                    (True, True): "both", (True, False): "within_only",
                    (False, True): "across_only", (False, False): "neither",
                }[row["within"] is not None, row["across"] is not None]
                groups[coverage].append(row["dive"])
                dives[row["dive"]][coverage] += 1
                for key in ("pooled", "within", "across"):
                    if row[key] is not None:
                        outcome = "correct" if row[key] == direction else (
                            "abstain" if row[key] == 0 else "incorrect"
                        )
                        dives[row["dive"]][f"{key}_{outcome}"] += 1
            common = ("within", "across")
            unbridged = [row for row in cases if not row["bridged"]]
            within = compare(cases, "pooled", "within", ("within",))
            support = within["blocks"]
            hits = within["correct_incorrect_abstain"]["within"][0]
            if not support:
                verdict = "NO_WITHIN_TRACE_SUPPORT"
            elif support < 10 or within["dives"] < 2:
                verdict = "ACCURACY_UNRESOLVED"
            elif hits / support < 0.95:
                verdict = "MISSES_ACCURACY_FLOOR"
            else:
                verdict = "MEETS_ACCURACY_FLOOR"
            report[f"{label}_{name}"] = {
                "published_correct_total": [sum(row["pooled"] == direction for row in cases), len(cases)],
                "coverage_blocks_dives": {
                    key: [len(groups[key]), len(set(groups[key]))]
                    for key in ("both", "within_only", "across_only", "neither")
                },
                "by_dive": dict(dives),
                "within_vs_across": compare(cases, *common, common),
                "pooled_vs_within": within,
                "pooled_vs_across": compare(cases, "pooled", "across", ("across",)),
                "against_persistence": {
                    method: compare(cases, method, "previous", (*common, "previous"))
                    for method in ("pooled", *common)
                },
                "short_total_moving_correct": list(map(sum, zip(*(row["short"] for row in cases)))) if cases else [0]*3,
                "pairs_pooled_within_across": list(map(sum, zip(*(row["pairs"] for row in cases)))) if cases else [0]*3,
                "within_cell_count_by_block": dict(Counter(len(row["within_cells"]) for row in cases)),
                "blocks_one_cell_majority": sum(
                    max((count for _, count in row["within_cells"]), default=0) > row["pairs"][1] / 2
                    for row in cases
                ),
                "time_ties": sum(row["ties"] for row in cases),
                "bridged_blocks": len(cases) - len(unbridged),
                "unbridged_within_vs_across": compare(unbridged, *common, common),
                "unbridged_pooled_vs_within": compare(unbridged, "pooled", "within", ("within",)),
                "verdict": verdict,
            }
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("--against", type=Path)
    parser.add_argument("--against-cases", type=Path)
    args = parser.parse_args()
    cases, exclusions = audit(args.inputs)
    report = {"exclusions": exclusions, "strata": summarise(cases)}
    if args.against is not None:
        serialised = json.loads(json.dumps(report))
        reference = json.loads(args.against.read_text(encoding="utf-8-sig"))
        if serialised != reference:
            for stratum, items in serialised["strata"].items():
                for key, value in items.items():
                    if value != reference["strata"][stratum][key]:
                        raise ValueError(f"Independent result disagrees in {stratum}, {key}")
            raise ValueError("Independent exclusions disagree")
    if args.against_cases is not None:
        reference = json.loads(args.against_cases.read_text(encoding="utf-8-sig"))
        if reference != cases:
            raise ValueError("Independent case details disagree")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
