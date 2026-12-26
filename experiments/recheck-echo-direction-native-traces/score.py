"""Reconstruct the published tag blocks and decompose their pairwise slopes."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
import os
from pathlib import Path

for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.io import loadmat

INPUTS = {
    "data": ("whale", "8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004"),
    "dive": ("diving", "64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6"),
    "echo": ("echo", "e1791fb944c9d9a43f5f69e8ca1170c90b968d3aaaafaff5a23a40b6cbe2ebcf"),
}
PUBLISHED = {"surface": [(16, 16), (4, 4)], "bottom": [(28, 28), (16, 16)]}


def inputs(directory):
    arrays = {}
    for suffix, (field, digest) in INPUTS.items():
        path = directory / f"sw17_196a_{suffix}.mat"
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Wrong input digest: {path.name}")
        arrays[suffix] = loadmat(path, squeeze_me=True, struct_as_record=False)[field]
    if any(len(array) != 27 for array in arrays.values()):
        raise ValueError("Expected 27 dive records in each file")
    for index, (whale, dive, echo) in enumerate(
        zip(arrays["data"], arrays["dive"], arrays["echo"]), 1
    ):
        if whale.dive_no != index or echo.dive_no != index or dive.name != "sw17_196a":
            raise ValueError(f"Unexpected deployment locator in dive {index}")
        if not np.array_equal(whale.CLclean, echo.CLclean):
            raise ValueError(f"Clean click clocks disagree in dive {index}")
    return arrays["dive"], arrays["echo"]


def direction(slopes):
    return int(np.sign(np.median(slopes))) if len(slopes) else None


def reconstruct(dives, echoes):
    rows = []
    exclusions = defaultdict(Counter)
    for number, (dive, echo) in enumerate(zip(dives, echoes), 1):
        depth = np.asarray(dive.depth_data, dtype=float)
        time = dive.dive_start + np.arange(len(depth)) / dive.depth_fs
        good = np.flatnonzero(np.isfinite(depth))
        for label, scale in (("surface", 750), ("bottom", -750)):
            counts = exclusions[label]
            cells = []
            for cell, array in enumerate(np.atleast_1d(getattr(echo, label))):
                if isinstance(array, np.ndarray) and not array.size:
                    counts["empty_entries"] += 1
                elif not isinstance(array, np.ndarray) or array.ndim != 2 or array.shape[1] != 3:
                    counts["invalid_shape_entries"] += 1
                else:
                    if not np.isfinite(array[:, :2]).all() or (array[:, 1] < 0).any():
                        raise ValueError(f"Invalid delay or time in {label} dive {number}, cell {cell}")
                    cells.append(np.column_stack((array[:, :2], np.full(len(array), cell),
                                                  np.arange(len(array)))))
                    counts["native_cells"] += 1
            if not cells:
                counts["dives_without_marks"] += 1
                continue
            marks = np.concatenate(cells)
            marks = marks[np.argsort(marks[:, 0], kind="stable")]
            previous = None
            for block, start in enumerate(np.arange(marks[0, 0], marks[-1, 0], 30.0)):
                marks_here = marks[(marks[:, 0] >= start) & (marks[:, 0] < start + 30)]
                preceding, previous = previous, None
                counts["candidate_blocks"] += 1
                if len(marks_here) < 8:
                    counts["too_few_marks"] += 1
                    continue
                t, delay, trace, row = marks_here.T
                span = np.ptp(t)
                if span < 10:
                    counts["short_span"] += 1
                    continue
                if not len(good) or t[0] < time[good[0]] or t[-1] > time[good[-1]]:
                    counts["pressure_uncovered"] += 1
                    continue
                z = np.interp(t, time[good], depth[good])
                right = np.searchsorted(time[good], t)
                bracketed = (right > 0) & (time[good[right]] != t)
                gaps = good[right[bracketed]] - good[right[bracketed] - 1]
                bridged = bool(np.any(gaps > 1))
                i, j = np.triu_indices(len(t), 1)
                delta = t[j] - t[i]
                long = delta > span / 4
                same_cell = trace[i] == trace[j]
                same = same_cell & long
                across = ~same_cell & long
                slope = np.median((z[j[long]] - z[i[long]]) / delta[long])
                if abs(slope) < 0.3:
                    counts["slow_pressure"] += 1
                    continue
                target = int(np.sign(slope))
                previous = target
                echo_delta = scale * (delay[j] - delay[i])
                signs = [direction(echo_delta[mask] / delta[mask]) for mask in (long, same, across)]
                short = same_cell & ~long & (delta > 0)
                short_dp = z[j[short]] - z[i[short]]
                short_moving = abs(short_dp / delta[short]) >= 0.3
                short_correct = np.sign(echo_delta[short][short_moving]) == np.sign(short_dp[short_moving])
                short_misses = np.flatnonzero(short)[short_moving][~short_correct]
                participating = Counter(int(cell) for cell in trace[i[same]])
                paired_rows = np.unique(np.column_stack((i[same], j[same])))
                rows.append({
                    "dive": number, "label": label, "block": block, "target": target,
                    "pooled": signs[0], "within": signs[1], "across": signs[2], "previous": preceding,
                    "pairs": [int(mask.sum()) for mask in (long, same, across)],
                    "within_cells": sorted(participating.items()),
                    "long_cells": len(np.unique(np.concatenate((trace[i[long]], trace[j[long]])))),
                    "ties": int((delta == 0).sum()), "bridged": bridged,
                    "short": [int(short.sum()), int(short_moving.sum()), int(short_correct.sum())],
                    "short_misses": [[int(i[k]), int(j[k])] for k in short_misses],
                    "locators": [[int(cell), int(index)] for cell, index in zip(trace, row)],
                    "within_endpoint_count": len(paired_rows),
                    "readout_time": float(np.max(t + delay)),
                })
    return rows, dict(exclusions)


def compare(rows, names, support):
    selected = [row for row in rows if all(row[method] is not None for method in support)]
    dives = defaultdict(list)
    counts = {}
    for method in names:
        hits = sum(row[method] == row["target"] for row in selected)
        zero = sum(row[method] == 0 for row in selected)
        counts[method] = [hits, len(selected) - hits - zero, zero]
    for row in selected:
        delta = int(row[names[0]] == row["target"]) - int(row[names[1]] == row["target"])
        dives[row["dive"]].append(delta)
    means = [sum(group) / len(group) for group in dives.values()]
    deletions = [(sum(means) - value) / (len(means) - 1) for value in means] if len(means) > 1 else []
    return {
        "blocks": len(selected), "dives": len(dives), "correct_incorrect_abstain": counts,
        "first_minus_second": {
            "pooled": (counts[names[0]][0] - counts[names[1]][0]) / len(selected) if selected else None,
            "equal_dive": sum(means) / len(means) if means else None,
            "deletion_range": [min(deletions), max(deletions)] if deletions else None,
        },
    }


def summarise(rows, exclusions):
    report = {"exclusions": exclusions, "strata": {}}
    for label, expected in PUBLISHED.items():
        for (target, heading), (published_hits, published_total) in zip(
            ((1, "diving"), (-1, "rising")), expected
        ):
            stratum = [row for row in rows if row["label"] == label and row["target"] == target]
            pooled_hits = sum(row["pooled"] == target for row in stratum)
            if (pooled_hits, len(stratum)) != (published_hits, published_total):
                raise ValueError(f"Published {label} {heading} score does not replay: "
                                 f"{pooled_hits}/{len(stratum)}")
            coverage = Counter()
            coverage_dives = defaultdict(set)
            dive_counts = defaultdict(Counter)
            for row in stratum:
                group = {
                    (True, True): "both", (True, False): "within_only",
                    (False, True): "across_only", (False, False): "neither",
                }[row["within"] is not None, row["across"] is not None]
                coverage[group] += 1
                coverage_dives[group].add(row["dive"])
                dive_counts[row["dive"]][group] += 1
                for method in ("pooled", "within", "across"):
                    sign = row[method]
                    if sign is not None:
                        outcome = "correct" if sign == target else ("abstain" if sign == 0 else "incorrect")
                        dive_counts[row["dive"]][f"{method}_{outcome}"] += 1
            common = ("within", "across")
            within = compare(stratum, ("pooled", "within"), ("within",))
            groups = ("both", "within_only", "across_only", "neither")
            supported = within["blocks"]
            if supported == 0:
                verdict = "NO_WITHIN_TRACE_SUPPORT"
            elif supported < 10 or within["dives"] < 2:
                verdict = "ACCURACY_UNRESOLVED"
            else:
                hits = within["correct_incorrect_abstain"]["within"][0]
                verdict = "MEETS_ACCURACY_FLOOR" if hits / supported >= .95 else "MISSES_ACCURACY_FLOOR"
            unbridged = [row for row in stratum if not row["bridged"]]
            report["strata"][f"{label}_{heading}"] = {
                "published_correct_total": [pooled_hits, len(stratum)],
                "coverage_blocks_dives": {name: [coverage[name], len(coverage_dives[name])] for name in groups},
                "by_dive": dict(sorted(dive_counts.items())),
                "within_vs_across": compare(stratum, common, common),
                "pooled_vs_within": within,
                "pooled_vs_across": compare(stratum, ("pooled", "across"), ("across",)),
                "against_persistence": {method: compare(stratum, (method, "previous"), (*common, "previous"))
                                        for method in ("pooled", *common)},
                "short_total_moving_correct": [sum(row["short"][i] for row in stratum) for i in range(3)],
                "pairs_pooled_within_across": [sum(row["pairs"][i] for row in stratum) for i in range(3)],
                "within_cell_count_by_block": dict(sorted(Counter(len(row["within_cells"]) for row in stratum).items())),
                "blocks_one_cell_majority": sum(
                    bool(row["within_cells"] and 2 * max(count for _, count in row["within_cells"]) > row["pairs"][1])
                    for row in stratum
                ),
                "time_ties": sum(row["ties"] for row in stratum),
                "bridged_blocks": len(stratum) - len(unbridged),
                "unbridged_within_vs_across": compare(unbridged, common, common),
                "unbridged_pooled_vs_within": compare(unbridged, ("pooled", "within"), ("within",)),
                "verdict": verdict,
            }
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    if args.cases is not None and args.cases.resolve().is_relative_to(Path(__file__).resolve().parents[2]):
        parser.error("--cases must be outside the checkout")
    cases, exclusions = reconstruct(*inputs(args.inputs))
    report = summarise(cases, exclusions)
    if args.cases is not None:
        args.cases.write_text(json.dumps(cases, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
