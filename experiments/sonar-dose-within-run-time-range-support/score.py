"""Count within-pass support for a prior-dose comparison. Output aggregates only."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import rdata

SOURCE_SHA = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
GROUPS = {
    "241": ("241a", "241b"),
    "243": ("243a",),
    "244-245": ("244a", "245a"),
    "248": ("248b",),
    "250": ("250a",),
    "253-254-255": ("253c", "254a", "255b", "255c"),
    "259": ("259b",),
}
TAG_GROUP = {"sw19_" + tag: group for group, tags in GROUPS.items() for tag in tags}
FIELDS = (
    "datetime", "SEL_max_incr", "NS", "TS", "depth_first", "fluken",
    "solarnoon", "Bathy_First", "SL_hrange_min",
)
EXCLUSIONS = (
    "run_window", "depth_invalid", "shallow", "history_context", "range_invalid",
)
TOLERANCES = {"time_only": None, "time_range": 0.25, "time_exact_range": 0.0}


def read_source(path):
    path = Path(path)
    if hashlib.sha256(path.read_bytes()).hexdigest() != SOURCE_SHA:
        raise ValueError("Unexpected S160W file digest")
    workspace = rdata.read_rda(path)
    table = workspace["mtab"]
    if len(table) != 17710:
        raise ValueError("Unexpected S160W row count")
    columns = {name: np.asarray(table[name], dtype=float) for name in FIELDS}
    columns["tag"] = np.asarray(table["ind"], dtype=str)
    columns["fit"] = np.asarray(workspace["fitBool_exposures"], dtype=float).reshape(-1)
    if any(column.shape != (17710,) for column in columns.values()):
        raise ValueError("Unexpected S160W column shape")
    return columns


def find_runs(columns, tag):
    indices = np.flatnonzero(columns["tag"] == tag)
    stamps = columns["datetime"][indices]
    if not np.isfinite(stamps).all():
        raise ValueError("Nonfinite timestamp in selected tag")
    times = np.rint(stamps * 1000).astype(np.int64)
    order = np.argsort(times)
    indices, times = indices[order], times[order]
    different = np.diff(times) != 0
    unique = np.r_[True, different] & np.r_[different, True]
    dose = columns["SEL_max_incr"][indices]
    marked = (
        unique & np.isfinite(dose) & (dose > 0) & (columns["fit"][indices] == 1)
        & (columns["NS"][indices] == 0) & (columns["TS"][indices] == 0)
    )
    marked_positions = np.flatnonzero(marked)
    split_at = np.flatnonzero(np.diff(times[marked_positions]) != 60000) + 1
    return [
        (indices[positions], times[positions])
        for positions in np.split(marked_positions, split_at) if len(positions)
    ]


def eligible_cuts(columns, indices, times):
    depth = columns["depth_first"][indices]
    flukes = columns["fluken"][indices]
    solar = columns["solarnoon"][indices]
    bathy = columns["Bathy_First"][indices]
    range_code = columns["SL_hrange_min"][indices]
    dose = columns["SEL_max_incr"][indices]
    cuts = []
    excluded = dict.fromkeys(EXCLUSIONS, 0)
    for index, time in enumerate(times):
        history = slice(index - 5, index)
        depths = depth[index - 5:index + 1]
        ranges = range_code[[index - 5, index - 2]] if index >= 5 else ()
        if index < 5 or index + 2 >= len(times):
            excluded["run_window"] += 1
        elif not np.isfinite(depths).all() or np.any(depths < -10):
            excluded["depth_invalid"] += 1
        elif depth[index] < 100:
            excluded["shallow"] += 1
        elif (
            not np.isfinite(flukes[history]).all() or np.any(flukes[history] < 0)
            or not np.isfinite(solar[index - 1])
            or not (np.isfinite(bathy[index - 1]) and bathy[index - 1] < 0)
        ):
            excluded["history_context"] += 1
        elif not all(np.isfinite(value) and 0 < value <= 25 for value in ranges):
            excluded["range_invalid"] += 1
        else:
            cuts.append((int(time), float(ranges[1]), float(dose[index - 2])))
    return cuts, excluded


def tally_pairs(cuts, tolerance):
    used = set()
    matched = contrasts = decreases = edges = contrast_edges = 0
    for left, (time, range_code, dose) in enumerate(cuts):
        for right in range(left + 1, len(cuts)):
            later_time, later_range, later_dose = cuts[right]
            if later_time - time > 120000:
                break
            if tolerance is not None and abs(later_range - range_code) > tolerance:
                continue
            delta = later_dose - dose
            edges += 1
            contrast_edges += abs(delta) >= 3
            if left not in used and right not in used:
                used.update((left, right))
                matched += 1
                contrasts += abs(delta) >= 3
                decreases += delta < -1e-9
    return {
        "matched": matched, "contrasts": contrasts, "decreases": decreases,
        "edges": edges, "contrast_edges": contrast_edges,
        "contrast_runs": int(contrasts > 0), "contrast_edge_runs": int(contrast_edges > 0),
    }


def summarize(run_results):
    grouped = {}
    for group in GROUPS:
        rows = [run for run in run_results if run["group"] == group]
        if not rows:
            raise ValueError(f"No marked runs in {group}")
        result = {key: sum(row[key] for row in rows) for key in ("rows", "eligible", *EXCLUSIONS)}
        result["runs"] = len(rows)
        for name in TOLERANCES:
            result[name] = {key: sum(row[name][key] for row in rows) for key in rows[0][name]}
        grouped[group] = result
    return grouped


def analyze(columns):
    run_results = []
    for tag, group in TAG_GROUP.items():
        for indices, times in find_runs(columns, tag):
            cuts, excluded = eligible_cuts(columns, indices, times)
            run_results.append({
                "group": group, "rows": len(indices), "eligible": len(cuts), **excluded,
                **{name: tally_pairs(cuts, tolerance) for name, tolerance in TOLERANCES.items()},
            })
    grouped = summarize(run_results)
    if len(run_results) != 27 or sum(row["rows"] for row in run_results) != 1070:
        raise ValueError("Marked-run inventory differs from #4484")
    return grouped


def decision(grouped):
    primary = [row["time_range"] for row in grouped.values()]
    supported = sum(row["contrasts"] >= 3 and row["contrast_runs"] >= 2 for row in primary)
    capable = sum(row["contrast_edges"] >= 3 and row["contrast_edge_runs"] >= 2 for row in primary)
    largest = max(grouped, key=lambda group: grouped[group]["time_range"]["matched"])
    without = [row["time_range"] for group, row in grouped.items() if group != largest]
    return {
        "supported_groups": supported,
        "verdict": "distributed" if supported >= 5 else "sparse",
        "groups_capable_before_disjoint_selection": capable,
        "coverage_gate_impossible_even_before_selection": capable < 5,
        "omit_largest_group": largest,
        "omit_largest_matches": sum(row["matched"] for row in without),
        "omit_largest_contrasts": sum(row["contrasts"] for row in without),
        "omit_largest_supported_groups": sum(
            row["contrasts"] >= 3 and row["contrast_runs"] >= 2 for row in without
        ),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    groups = analyze(read_source(parser.parse_args().input))
    print(json.dumps({"groups": groups, "decision": decision(groups)}, indent=2))
