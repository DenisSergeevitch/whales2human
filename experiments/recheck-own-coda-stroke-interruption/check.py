"""Recount matches and movement outcomes from the native sample indexes."""

import argparse
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.signal import detrend

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score


def energy(trace, window):
    axes = detrend(trace.acc[window], axis=0, type="linear")
    return float(np.sqrt(np.mean(np.einsum("ij,ij->i", axes, axes))))


def recount_outcome(trace, last, cue):
    initial = None
    for delay in range(5, 16):
        start = last + delay
        stop = start + 10
        full = trace.span(start, stop)
        assert full is not None
        after = energy(trace, full)
        if initial is None:
            initial = after
        if after > .45 * cue.energy:
            continue
        head = trace.p[trace.span(start, start + 1)]
        tail = trace.p[trace.span(stop - 1, stop)]
        if min(trace.p[full]) >= 20 and cue.depth_sign * (np.median(tail) - np.median(head)) >= 2:
            return delay, after
    return None, initial


def recount_selection(entries, grid, inspect):
    excursions = set()
    done = []
    for mark, first, last, history, supporting_reason in entries:
        result = None
        reason = supporting_reason
        if history is not None:
            reason = "excursion_already_matched"
            if history.excursion not in excursions:
                reason = "cue_near_previous_control"
                if not any(abs(last - selected) < 70 for _, selected in done):
                    reason = "no_control"
                    best = float("inf")
                    for event in grid:
                        if abs(event - last) < 70 or any(
                            min(abs(event - a), abs(event - b)) < 70 for a, b in done
                        ):
                            continue
                        h, _ = inspect(event - (last - first), event)
                        if h is None or h.depth_sign != history.depth_sign:
                            continue
                        distance = [abs(x - y) / scale for x, y, scale
                                    in zip(history.values, h.values, score.CALIPERS)]
                        total = sum(distance)
                        if max(distance) <= 1 + 1e-10 and total < best:
                            best, result = total, (event, h)
                    if result is not None:
                        reason = "matched"
                        excursions.add(history.excursion)
                        done.append((last, result[0]))
        yield mark, first, last, history, reason, result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("retag", type=Path)
    parser.add_argument("directory", type=Path)
    parser.add_argument("cases", type=Path)
    args = parser.parse_args()
    marks, flags, links, outside_links, manifest, dates = score.run_inputs(args.retag, args.directory, args.cases, check=True)
    cases = {}
    with args.cases.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            key = row["tag"], row["mode"], int(row["line"])
            if key in cases:
                raise AssertionError(f"Repeated case {key}")
            cases[key] = row
    counts = Counter()
    date_counts = defaultdict(Counter)
    peak_counts = defaultdict(Counter)
    for tag in score.TAGS:
        fs, pressure, acc = score.load_tag(args.directory, manifest, tag)
        for mode in score.MODES:
            trace, annotation, grid, cached = score.prepare(tag, fs, pressure, acc, marks["sw" + tag[5:]], mode)
            if mode == "forward":
                for line, reason in annotation.reason.items():
                    row = cases.pop((tag, mode, line))
                    assert row["status"] == reason
                    counts["refusals"] += 1
            entries = score.candidates(mode, trace, annotation, flags, links, outside_links)
            for mark, first, last, cue, reason, match in recount_selection(entries, grid, cached):
                row = cases.pop((tag, mode, mark.line))
                assert row["status"] == reason and row["date"] == dates[tag]
                if match is None:
                    counts["refusals"] += 1
                    continue
                control, history = match
                assert float(row["control_last"]) == control
                counts["pairs"] += 1
                flags_by_side = []
                for side, t, prior in (("cue", last, cue), ("control", control, history)):
                    delay, motion = recount_outcome(trace, t, prior)
                    assert (row[side + "_offset"] or None) == (str(delay) if delay is not None else None)
                    assert abs(float(row[side + "_energy"]) - motion) <= 1e-10
                    counts["movement windows"] += 1
                    date_counts[mode][side] += delay is not None
                    pre, post = map(int, row[side + "_strokes"].split("/"))
                    peak_counts[mode][side, "hit" if delay is not None else "miss", "drop" if post < pre else "no drop"] += 1
                    flags_by_side.append(delay is not None)
                date_counts[mode]["pairs"] += 1
                date_counts[mode]["discordant"] += flags_by_side[0] != flags_by_side[1]
            cached.cache_clear()
    assert not cases, sorted(cases)[:5]
    print(f"Independent recount agrees: {counts['pairs']} pairs, {counts['movement windows']} direct outcomes, "
          f"{counts['refusals']} refusals.")
    for mode in score.MODES:
        n = date_counts[mode]
        print(f"{mode}: {n['cue']}/{n['pairs']} cue vs {n['control']}/{n['pairs']} control; "
              f"{n['discordant']} discordant pairs")
        print("  stroke-count diagnostic:", "; ".join(
            f"{side} {verdict} drops {peak_counts[mode][side, verdict, 'drop']}/"
            f"{sum(peak_counts[mode][side, verdict, label] for label in ('drop', 'no drop'))}"
            for side in ("cue", "control") for verdict in ("hit", "miss")
        ))


if __name__ == "__main__":
    main()
