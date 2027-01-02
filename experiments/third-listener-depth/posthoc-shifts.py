"""Post-hoc checks of the third-listener depth test. Does not change the verdict.

Replays the 999 circular shifts of score.py and counts how many dates each
shift keeps. Then reports the primary statistic at both clock offsets.

    python3 -I experiments/third-listener-depth/posthoc-shifts.py S19A_CSV S06_DIR
"""
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import score  # noqa: E402


def observed(adds, wear, depth, codas):
    scored = []
    directions = []
    for date, caller, listener, _, _ in score.DIRECTIONS:
        add = adds[(caller, listener)]
        rows, _, overlap, focal_rows = score.score_direction(
            date, caller, listener, add, wear, depth, adds, codas, tally=False
        )
        scored.extend(rows)
        directions.append((date, caller, listener, add, overlap, focal_rows))
    return scored, directions


def shifts(directions, primary, adds, wear, depth, codas):
    rng = np.random.default_rng(score.SEED)
    dates = sorted({d[0] for d in directions})
    kept = Counter()
    missing = Counter()
    beat = 0
    beat_all = 0
    for _ in range(score.N_SHIFT):
        shifted = []
        for date, caller, listener, add, (ov_c0, ov_c1), focal_rows in directions:
            length = ov_c1 - ov_c0
            u = float(rng.uniform(0.0, length)) if length > 0 else 0.0
            starts = []
            for coda in focal_rows:
                if length <= 0 or not (ov_c0 <= coda["start"] <= ov_c1):
                    starts.append(coda["start"])
                    continue
                starts.append(ov_c0 + ((coda["start"] - ov_c0 + u) % length))
            rows, _, _, _ = score.score_direction(
                date, caller, listener, add, wear, depth, adds, codas, starts=starts, tally=False
            )
            shifted.extend(rows)
        present = {r["date"] for r in shifted}
        kept[len(present)] += 1
        for date in dates:
            if date not in present:
                missing[date] += 1
        stat = score.primary_of(shifted)
        if stat is not None and stat >= primary:
            beat += 1
            if len(present) == len(dates):
                beat_all += 1
    print(f"replayed shift p {(1 + beat) / (score.N_SHIFT + 1):.4f}")
    for n in range(len(dates), -1, -1):
        print(f"shifts with {n} of {len(dates)} dates: {kept[n]}")
    for date in dates:
        print(f"shifts with no eligible cue on {date}: {missing[date]}")
    print(f"shifts reaching the observed statistic: {beat}, of which {beat_all} kept all {len(dates)} dates")


def clock_offsets(wear, depth, codas):
    for sign in (-1.0, 1.0):
        delta = {(caller, listener): sign * bound for _, caller, listener, _, bound in score.DIRECTIONS}
        scored, _ = observed(score.build_adds(delta), wear, depth, codas)
        means, _, _ = score.date_means(scored)
        primary = score.primary_of(scored)
        print(f"clock move {sign:+.0f} bound: scored {len(scored)} primary {primary:.6f}")
        print("  date means excess", {d: round(means[d], 4) for d in sorted(means)})


def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: posthoc-shifts.py S19A_CSV S06_DIR")
    wear = score.load_wear()
    depth = score.load_depth(sys.argv[2])
    codas = score.load_codas(sys.argv[1])
    adds = score.build_adds()
    scored, directions = observed(adds, wear, depth, codas)
    primary = score.primary_of(scored)
    print(f"posthoc does not change the verdict; observed scored {len(scored)} primary {primary:.6f}")
    shifts(directions, primary, adds, wear, depth, codas)
    clock_offsets(wear, depth, codas)


if __name__ == "__main__":
    main()
