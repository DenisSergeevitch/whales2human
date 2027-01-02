"""Independently reconstruct within-pass support from the pinned S160W data."""

import argparse
from collections import Counter
from itertools import combinations
from math import isfinite
from pathlib import Path
import runpy


def segments(columns, indices):
    indexed = sorted((round(float(columns["datetime"][row]) * 1000), row) for row in indices)
    counts = Counter(stamp for stamp, _ in indexed)
    by_time = {
        stamp: row for stamp, row in indexed
        if counts[stamp] == 1 and columns["fit"][row] == 1
        and columns["NS"][row] == 0 and columns["TS"][row] == 0
        and isfinite(columns["SEL_max_incr"][row]) and columns["SEL_max_incr"][row] > 0
    }
    for first in by_time:
        if first - 60000 in by_time:
            continue
        segment = {}
        stamp = first
        while stamp in by_time:
            segment[stamp] = by_time[stamp]
            stamp += 60000
        yield segment


def collect_cuts(columns, segment, counts):
    cuts = {}
    steps = tuple(range(-300000, 120001, 60000))
    for stamp in segment:
        if any(stamp + step not in segment for step in steps):
            counts["run_window"] += 1
            continue
        history = [segment[stamp + step] for step in steps[:5]]
        now = segment[stamp]
        depth = [columns["depth_first"][row] for row in [*history, now]]
        if any(not isfinite(value) or value < -10 for value in depth):
            counts["depth_invalid"] += 1
            continue
        if depth[-1] < 100:
            counts["shallow"] += 1
            continue
        stroke = [columns["fluken"][row] for row in history]
        solar = columns["solarnoon"][history[-1]]
        bottom = columns["Bathy_First"][history[-1]]
        if not (all(isfinite(value) and value >= 0 for value in stroke)
                and isfinite(solar) and isfinite(bottom) and bottom < 0):
            counts["history_context"] += 1
            continue
        onset_range, cue_range = (columns["SL_hrange_min"][history[i]] for i in (0, 3))
        if not (0 < onset_range <= 25 and 0 < cue_range <= 25):
            counts["range_invalid"] += 1
            continue
        cuts[stamp] = (cue_range, columns["SEL_max_incr"][history[3]])
    return cuts


def count_matches(cuts, tolerance):
    graph = [
        (first, second)
        for first, second in combinations(sorted(cuts), 2)
        if second - first <= 120000
        and (tolerance is None or abs(cuts[first][0] - cuts[second][0]) <= tolerance)
    ]
    selected = []
    queue = graph.copy()
    while queue:
        edge = queue[0]
        selected.append(edge)
        queue = [candidate for candidate in queue if all(vertex not in edge for vertex in candidate)]
    all_contrasts = sum(abs(cuts[b][1] - cuts[a][1]) >= 3 for a, b in graph)
    contrasts = sum(abs(cuts[b][1] - cuts[a][1]) >= 3 for a, b in selected)
    backwards = sum(cuts[a][1] - cuts[b][1] > 1e-9 for a, b in selected)
    return {
        "matched": len(selected), "contrasts": int(contrasts), "decreases": int(backwards),
        "edges": len(graph), "contrast_edges": int(all_contrasts),
        "contrast_runs": int(contrasts != 0), "contrast_edge_runs": int(all_contrasts != 0),
    }


def recount(columns, tag_groups):
    indices_by_tag = {
        tag: [row for row, name in enumerate(columns["tag"]) if name == tag]
        for tag in tag_groups
    }
    grouped = {}
    for tag, group in tag_groups.items():
        totals = grouped.setdefault(group, Counter(dict.fromkeys([
            "rows", "eligible", "runs", "run_window", "depth_invalid", "shallow",
            "history_context", "range_invalid",
        ], 0)))
        for segment in segments(columns, indices_by_tag[tag]):
            totals.update(rows=len(segment), runs=1)
            cuts = collect_cuts(columns, segment, totals)
            totals.update(eligible=len(cuts))
            for name, tolerance in (("time_only", None), ("time_range", 0.25), ("time_exact_range", 0)):
                for field, count in count_matches(cuts, tolerance).items():
                    totals[name, field] += count
    results = {}
    for group, totals in grouped.items():
        row = {key: value for key, value in totals.items() if isinstance(key, str)}
        for name in ("time_only", "time_range", "time_exact_range"):
            row[name] = {key[1]: value for key, value in totals.items() if isinstance(key, tuple) and key[0] == name}
        results[group] = row
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    scorer = runpy.run_path(str(Path(__file__).with_name("score.py")))
    data = scorer["read_source"](args.input)
    actual = scorer["analyze"](data)
    checked = recount(data, scorer["TAG_GROUP"])
    if actual != checked:
        raise ValueError(f"Independent group counts differ: {checked}")
    match = {group: row["time_range"] for group, row in checked.items()}
    supported = {group for group, row in match.items() if row["contrasts"] >= 3 and row["contrast_runs"] >= 2}
    capable = {group for group, row in match.items() if row["contrast_edges"] >= 3 and row["contrast_edge_runs"] >= 2}
    largest = min(match, key=lambda group: (-match[group]["matched"], group))
    remaining = [row for group, row in match.items() if group != largest]
    expected = {
        "supported_groups": len(supported),
        "verdict": "distributed" if len(supported) >= 5 else "sparse",
        "groups_capable_before_disjoint_selection": len(capable),
        "coverage_gate_impossible_even_before_selection": len(capable) < 5,
        "omit_largest_group": largest,
        "omit_largest_matches": sum(row["matched"] for row in remaining),
        "omit_largest_contrasts": sum(row["contrasts"] for row in remaining),
        "omit_largest_supported_groups": len(supported - {largest}),
    }
    if scorer["decision"](actual) != expected:
        raise ValueError(f"Independent decision differs: {expected}")
    print(f"CHECK PASS: {sum(row['eligible'] for row in checked.values())} cuts across {len(checked)} groups")
