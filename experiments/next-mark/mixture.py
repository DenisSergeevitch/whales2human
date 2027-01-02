"""Post-hoc S429C mixture bounds at 5 s, half=all (not forecasts)."""

import argparse
import json
from collections.abc import Sequence
from math import fsum
from pathlib import Path

from cohort import (
    HASH_SCALE, Anchor, BenchmarkError, coverage_passes, outcome, phase,
    read_inputs, require, select_days,
)

M = 0.5
DELAY = 5
# Each pair holds the benchmark's normalized target Y and phase prediction F.
type Pair = tuple[float, float]


def judge(anchor: Anchor, times: Sequence[int]) -> tuple[Pair, bool]:
    off, fnum, den = phase(anchor, DELAY)
    y, _ = outcome(times, anchor.t, off, den)
    # Times are sorted, and a mark exactly at E is not later than E.
    no_later_mark = (times[-1] - anchor.t) * (2 * HASH_SCALE) <= off
    return (y, fnum / den), no_later_mark


def fit_alpha(groups: Sequence[Sequence[Pair]]) -> float:
    """Minimize equal-group MAE; return the lower weighted median, clipped to [0, 1]."""
    knots = []
    for group in groups:
        for y, f in group:
            delta = f - M
            if delta != 0:
                # |M + a*delta - Y| = |delta| * |a - (Y-M)/delta|.
                root = (y - M) / delta
                knots.append((min(1.0, max(0.0, root)), abs(delta) / len(group)))
    if not knots:
        return 0.0  # F=M throughout: every alpha has the same loss.
    halfway = fsum(weight for _, weight in knots) / 2
    accumulated = 0.0
    for root, weight in sorted(knots):
        accumulated += weight
        if accumulated >= halfway:
            return root
    raise RuntimeError("weighted median not reached")


def mae(group: Sequence[Pair], alpha: float) -> float:
    return fsum(abs(M + alpha * (f - M) - y) for y, f in group) / len(group)


def summarize(groups: Sequence[Sequence[Pair]]) -> dict[str, float]:
    shared = fit_alpha(groups)
    baseline = fsum(mae(g, 0.0) for g in groups) / len(groups)
    phase_mae = fsum(mae(g, 1.0) for g in groups) / len(groups)
    shared_mae = fsum(mae(g, shared) for g in groups) / len(groups)
    per_group_mae = fsum(mae(g, fit_alpha([g])) for g in groups) / len(groups)
    return dict(mae_m=baseline, mae_f=phase_mae, shared_alpha=shared,
                shared_mae=shared_mae, shared_gain_over_m=baseline - shared_mae,
                per_group_mae=per_group_mae, per_group_gain_over_m=baseline - per_group_mae)


def run(cues: Path, tags: Path) -> dict[str, object]:
    metadata, series, inputs = read_inputs(cues, tags)
    days = [d for d in select_days(metadata, series) if d.eligible]
    require(coverage_passes(days), "benchmark coverage gate did not pass")
    groups: list[list[Pair]] = []
    evaluated_tags = set()
    no_later_mark = 0
    for day in days:
        group: list[Pair] = []
        for anchor in day.anchors:
            pair, absent = judge(anchor, series[anchor.tag])
            group.append(pair)
            no_later_mark += absent
            evaluated_tags.add(anchor.tag)
        groups.append(group)
    return dict(delay_s=DELAY, half="all", input_sha256=inputs, groups=len(groups),
                anchors=sum(map(len, groups)), evaluated_tags=len(evaluated_tags),
                no_later_mark=no_later_mark, **summarize(groups))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cues", type=Path, required=True)
    parser.add_argument("--tags", type=Path, required=True)
    args = parser.parse_args()
    try:
        result = run(args.cues, args.tags)
    except BenchmarkError as exc:
        parser.exit(1, f"error: {exc}\n")
    except (OSError, ValueError, StopIteration):
        parser.exit(1, "error: cannot read the inputs\n")
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
