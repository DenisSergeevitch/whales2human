#!/usr/bin/env python3
"""Post hoc, after the score and after review. Does not change the planned score or verdict.

1. The planned interval is the 2.5th and 97.5th percentiles of the recorder-day means.
   This redraw reports a 95% interval for the equal-day mean.
2. The plan's comparison-whale rule does not name the Virginia-tick or uneven screens.
   score.py and recount.py apply those screens to comparison whales. This recount
   drops only that extra screen and reports the count under that reading.
"""
from __future__ import annotations

import importlib.util
import inspect
import math
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEED = 20261228
DRAWS = 20000


def load_score():
    spec = importlib.util.spec_from_file_location("resident_close_score", HERE / "score.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def percentile(values, q):
    ordered = sorted(values)
    n = len(ordered)
    rank = (n - 1) * q
    lo = int(math.floor(rank))
    hi = int(math.ceil(rank))
    if lo == hi:
        return ordered[lo]
    weight = rank - lo
    return ordered[lo] * (1.0 - weight) + ordered[hi] * weight


def main():
    score = load_score()
    score.check_inputs()
    days = score.load_days()
    _, pairs = score.collect(days)
    means = list(score.day_means(pairs, "excess").values())
    primary = sum(means) / len(means)
    rng = random.Random(SEED)
    draws = []
    n = len(means)
    for _ in range(DRAWS):
        draws.append(sum(means[rng.randrange(n)] for _i in range(n)) / n)
    print(f"planned_pairs {len(pairs)}")
    print(f"planned_days {n}")
    print(f"equal_day_mean {primary:.6f}")
    print(f"day_p025 {percentile(means, 0.025):.6f}")
    print(f"day_p975 {percentile(means, 0.975):.6f}")
    print(f"seed {SEED}")
    print(f"draws {DRAWS}")
    print(f"mean_p025 {percentile(draws, 0.025):.6f}")
    print(f"mean_p975 {percentile(draws, 0.975):.6f}")

    source = inspect.getsource(score.collect)
    needle = "                        if tick(recorder, other) or not uneven_ok(other):\n                            continue\n"
    if needle not in source:
        raise SystemExit("comparison screen lines not found")
    exec(source.replace(needle, "                        pass\n", 1), score.__dict__)
    counts, other_pairs = score.collect(days)
    other_primary = score.primary_of(other_pairs)
    lengths = score.resident_lengths()
    beat = 0
    for i in range(score.N_SHIFT):
        shift_rng = random.Random(score.SEED + i)
        shift_of = {}
        for recorder, recording, whale, length in lengths:
            if length >= 2:
                shift_of[(recorder, recording, whale)] = shift_rng.randrange(1, length)
        _, shifted = score.collect(days, shift_of)
        if score.primary_of(shifted) >= other_primary:
            beat += 1
    other_days = {(row["recorder"], row["day"]) for row in other_pairs}
    other_recorders = {row["recorder"] for row in other_pairs}
    print(f"without_comparison_screens_pairs {len(other_pairs)}")
    print(f"without_comparison_screens_days {len(other_days)}")
    print(f"without_comparison_screens_recorders {len(other_recorders)}")
    print(f"without_comparison_screens_primary {other_primary:.6f}")
    print(f"without_comparison_screens_shift_p {(1 + beat) / (score.N_SHIFT + 1):.4f}")
    print(f"without_comparison_screens_drop_no_comparison {counts['drop_no_comparison']}")
    print("planned_score_unchanged yes")


if __name__ == "__main__":
    main()
