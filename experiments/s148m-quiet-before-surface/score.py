"""Held-date forecasting of the next surface mark from S148M minutes."""

from __future__ import annotations

import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
import hashlib
import json
from math import comb, isfinite
from pathlib import Path
import re
import warnings

DIGEST = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
FIELDS = ["Tag_ID", "Start_UTC", "sfromtot", "depth_first", "RC_prop", "Session"]
NO_SONAR_BASELINE = {"sw05_199a", "sw05_199b", "sw05_199c", "sw17_182a"}
CALM = {"Baseline", "Tagging", "Post Tagging"}


@dataclass(frozen=True)
class Landmark:
    tag: str
    time: int
    block: str
    history: tuple[int, int, int]
    quiet: bool
    visit: bool


def read_records(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected S148M digest")
    import rdata

    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        frame = rdata.read_rda(path)["mtab"]
    records = defaultdict(list)
    for tag, utc, sec, depth, prop, session in frame[FIELDS].itertuples(index=False, name=None):
        if not re.fullmatch(r"sw\d\d_\d\d\d[a-z]", str(tag)):
            raise ValueError(f"Invalid tag identifier: {tag!r}")
        phase = None if str(session) in {"<NA>", "nan", "None", ""} else str(session)
        records[str(tag)].append((float(utc), float(sec), float(depth), float(prop) / 60, phase))
    return records


def group_tags(records):
    blocks = []
    for tag in sorted(records):
        year, day = int(tag[2:4]), int(tag[5:8])
        clocks = [(utc, utc - sec) for utc, sec, _, _, _ in records[tag] if isfinite(utc) and isfinite(sec)]
        if not clocks:
            raise ValueError(f"No recording clock for {tag}")
        origin = min(offset for _, offset in clocks)
        if any(abs(offset - origin) > 0.5 for _, offset in clocks):
            raise ValueError(f"Inconsistent recording origin for {tag}")
        lo, hi = min(utc for utc, _ in clocks) // 86400, max(utc for utc, _ in clocks) // 86400
        days = range(int(lo), int(hi) + 1)
        matched = [
            i for i, group in enumerate(blocks)
            if any(abs(day - other) <= 1 and year == y for y, other in group[1])
            or any(d in group[2] for d in days)
        ]
        group = ({tag}, {(year, day)}, set(days))
        for i in reversed(matched):
            for items, prior in zip(group, blocks.pop(i)):
                items.update(prior)
        blocks.append(group)
    return {tag: min(tags) for tags, _, _ in blocks for tag in tags}


def risk_set(records, groups):
    landmarks = []
    rejected = Counter()
    for tag, rows in sorted(records.items()):
        if tag in NO_SONAR_BASELINE:
            rejected["excluded_tags"] += 1
            continue
        rows = [row for row in rows if isfinite(row[1])]
        anchor = min(row[1] for row in rows)
        first_exposure = min(
            (sec for _, sec, _, _, phase in rows if phase is not None and phase not in CALM),
            default=float("inf"),
        )
        grid = {}
        duplicate = set()
        for _, sec, depth, prop, phase in rows:
            minute = round((sec - anchor) / 60)
            if abs(sec - anchor - 60 * minute) > 0.5:
                rejected["off_grid_rows"] += 1
                continue
            if minute in grid:
                duplicate.add(minute)
            grid[minute] = (sec, depth, prop, phase)
        rejected["duplicate_minutes"] += len(duplicate)
        depth = {
            minute: d for minute, (sec, d, _, phase) in grid.items()
            if minute not in duplicate and phase == "Baseline" and sec < first_exposure
            and isfinite(d) and d >= 0
        }
        recent = None
        previous = None
        for t in sorted(depth):
            if previous != t - 1:
                recent = None
            previous = t
            if depth[t] < 2:
                recent = t
            if t % 5:
                continue
            if depth[t] < 2:
                rejected["already_shallow"] += 1
            elif any(i not in depth for i in range(t - 10, t + 6)):
                rejected["incomplete_depth"] += 1
            elif recent is None:
                rejected["no_prior_shallow"] += 1
            else:
                prop = [grid[i][2] for i in range(t - 10, t)]
                if not all(isfinite(value) and 0 <= value <= 1 for value in prop):
                    rejected["incomplete_clicks"] += 1
                    continue
                d = bisect_right((20, 100, 400, 800), depth[t])
                v = bisect_right((-25, 25), depth[t] - depth[t - 5])
                age = bisect_right((20, 40, 60), t - recent)
                landmarks.append(Landmark(
                    tag, t, groups[tag], (d, v, age), not any(prop),
                    any(depth[i] < 2 for i in range(t + 1, t + 6)),
                ))
    return landmarks, dict(rejected)


def keys(row):
    return (), row.history[:2], row.history, (*row.history, row.quiet)


def cross_validate(landmarks):
    groups = defaultdict(list)
    for row in landmarks:
        groups[row.block].append(row)
    if len(groups) < 2:
        raise ValueError("At least two scored groups are required for held-out forecasts")
    comparisons = []
    misses = []
    for block, test in sorted(groups.items()):
        totals = Counter()
        events = Counter()
        for row in landmarks:
            if row.block != block:
                for key in keys(row):
                    totals[key] += 1
                    events[key] += row.visit
        sq = [Fraction(0)] * 3
        false_negatives = [0] * 3
        for row in test:
            all_rows, movement, history, quiet = keys(row)
            p0 = Fraction(events[all_rows] + 1, totals[all_rows] + 2)
            p_move = (events[movement] + 20 * p0) / (totals[movement] + 20)
            p_history = (events[history] + 20 * p_move) / (totals[history] + 20)
            p_quiet = (events[quiet] + 10 * p_history) / (totals[quiet] + 10)
            for i, p in enumerate((p0, p_history, p_quiet)):
                sq[i] += (p - row.visit) ** 2
                false_negatives[i] += row.visit and p < Fraction(1, 2)
            if row.visit and min(p_history, p_quiet) < Fraction(1, 2):
                misses.append((row.tag, row.time, p_history < Fraction(1, 2), p_quiet < Fraction(1, 2)))
        comparisons.append({
            "block": block, "tags": sorted({row.tag for row in test}), "n": len(test),
            "events": sum(row.visit for row in test), "quiet": sum(row.quiet for row in test),
            "quiet_events": sum(row.quiet and row.visit for row in test),
            "loss": [loss / len(test) for loss in sq], "misses": false_negatives,
        })
    return comparisons, misses


def mean(values):
    return sum(values) / len(values)


def run(landmarks, rejected):
    comparisons, misses = cross_validate(landmarks)
    deltas = [v["loss"][1] - v["loss"][2] for v in comparisons]
    npos, nneg = sum(v > 0 for v in deltas), sum(v < 0 for v in deltas)
    n = npos + nneg
    sign_p = min(1, Fraction(2 * sum(comb(n, i) for i in range(min(nneg, npos) + 1)), 2**n))
    largest = min(comparisons, key=lambda v: (-v["n"], v["block"]))["block"]
    remaining = [row for row in landmarks if row.block != largest]
    refit = None
    if len(comparisons) >= 3:
        refit, _ = cross_validate(remaining)
        refit = mean([v["loss"][1] - v["loss"][2] for v in refit])
    adequate = sum(min(v["quiet"], v["n"] - v["quiet"]) >= 3 for v in comparisons)
    delta = mean(deltas)
    verdict = "INCONCLUSIVE"
    if adequate >= 6:
        if delta >= Fraction(2, 1000) and sign_p <= Fraction(5, 100) and refit > 0:
            verdict = "EXPLORATORY_GAIN"
        elif delta <= 0:
            verdict = "FIXED_FORECAST_FAILED"
    averaged = [mean([v["loss"][i] for v in comparisons]) for i in range(3)]
    drop = [mean(deltas[:i] + deltas[i + 1:]) for i in range(len(deltas))]
    out = {
        "blocks": comparisons, "n": len(landmarks), "events": sum(row.visit for row in landmarks),
        "quiet": sum(row.quiet for row in landmarks), "loss": averaged, "delta": delta,
        "adequate_blocks": adequate, "positive_blocks": npos, "negative_blocks": nneg,
        "sign_p": sign_p, "largest_block": largest, "largest_refit_delta": refit,
        "omit_each_score_range": [min(drop), max(drop)], "exclusions": rejected, "verdict": verdict,
    }
    return out, misses


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--private-miss-log", type=Path)
    args = parser.parse_args()
    records = read_records(args.input)
    result, misses = run(*risk_set(records, group_tags(records)))
    print(json.dumps(result, default=float, indent=2, sort_keys=True))
    if args.private_miss_log:
        args.private_miss_log.write_text(json.dumps(misses, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
