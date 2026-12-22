"""Cross-check W02 selections, outcomes and bounds with shallow intervals."""
import math
import sys
from bisect import bisect_left
from collections import Counter
from fractions import Fraction
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from w02_right_edge import Decision, arguments, load_raw, read_inputs, report


def shallow_runs(shallow):
    boundaries = np.flatnonzero(np.diff(shallow, prepend=False, append=False))
    return [(int(a), int(b)) for a, b in zip(boundaries[::2], boundaries[1::2])]


def interval_check(raw, calls, manifest, excluded, date, tag):
    windows = np.lib.stride_tricks.sliding_window_view(raw, 5)
    depth = np.concatenate((np.full(4, np.nan), np.median(windows, axis=1)))
    runs = shallow_runs(depth <= 10)
    starts = [start for start, stop in runs if stop - start >= 50]
    left_at_end = runs[-1][0] if runs and runs[-1][1] == len(depth) else len(depth)
    by_id = {}
    first_by_excursion = {}
    issues = Counter()

    for c in calls:
        if c["n"] < 5:
            continue
        span = sum(c["ici"][:4])
        fifth = math.floor((c["t"] + span) * 10)
        if not 4 <= fifth < len(depth):
            continue
        followup = len(depth) - fifth
        if followup < 12050:
            issues["tail prefixes"] += 1
        if c["whale"] != "1":
            continue
        if followup < 12050:
            issues["tail wearer prefixes"] += 1
        if not depth[fifth] > 10:
            continue
        if followup < 12050:
            issues["tail deep wearer prefixes"] += 1
        i = bisect_left(starts, fifth)
        last_visit = starts[i - 1] if i else -1
        next_visit = starts[i] if i < len(starts) else len(depth)
        if next_visit < min(fifth + 12000, len(depth)):
            away, offset = 0, next_visit - fifth
        else:
            # All-deep and all-shallow extensions span the compatible outcomes.
            away, offset = (1 if left_at_end >= fifth + 12000 else None), None
        # W02 samples rounded indices, so guard at the actual sample index.
        i6 = round(10 * (c["t"] - 6))
        earlier = depth[i6] if i6 >= 4 else np.nan
        later = depth[round(10 * (c["t"] - 1))]
        result = None
        if i6 >= 4 and np.isfinite(earlier) and np.isfinite(later):
            result = Decision(date, tag, c["row"], int(span < .5), int((later - earlier) / 5 >= .9),
                              away, followup, offset)
        by_id[c["row"]] = (last_visit, result)
        if last_visit in first_by_excursion:
            if followup < 12050:
                issues["tail deep prefixes after excursion's first decision"] += 1
            continue
        if c["row"] in excluded:
            issues["tail screened" if followup < 12050 else "covered screened"] += 1
        else:
            first_by_excursion[last_visit] = (c["row"], followup)

    base, added, full_ids = [], [], set()
    occupied = set()
    for r in manifest:
        excursion, d = by_id[r["dialogue_row"]]
        if d is None or d.followup < 12050 or (d.fast, d.down, d.away) != (
            r["fast"], r["descending"], r["away"]
        ):
            raise ValueError(f"Checker disagrees at original row {r['dialogue_row']}")
        if excursion in occupied:
            raise ValueError(f"Duplicate manifest excursion at row {r['dialogue_row']}")
        occupied.add(excursion)
        base.append(d)

    for excursion, (key, followup) in first_by_excursion.items():
        if followup >= 12050:
            full_ids.add(key)
        elif excursion in occupied:
            issues["tail manifest collision"] += 1
        elif by_id[key][1] is None:
            issues["tail movement unavailable"] += 1
        else:
            added.append(by_id[key][1])
    return base, added, full_ids, issues


def endpoint_check(rows):
    counts = Counter((r.fast, r.away) for r in rows)
    risks = []
    gaps = []
    for minimize in (True, False):
        labels = [r.away if r.away is not None else r.fast ^ minimize for r in rows]
        after_fast = [label for r, label in zip(rows, labels) if r.fast]
        after_slow = [label for r, label in zip(rows, labels) if not r.fast]
        if after_fast and after_slow:
            risks.append(Fraction(sum(after_fast), len(after_fast))
                         - Fraction(sum(after_slow), len(after_slow)))
        gaps.append(sum(int(r.fast == label) - int(r.down == label) for r, label in zip(rows, labels)))
    return counts, tuple(risks) if risks else None, tuple(gaps)


def main():
    args = arguments()
    manifest, dates, calls, excluded = read_inputs(args.dialogues)
    base, added, full_ids, issues = [], [], set(), Counter()
    for tag, date in dates.items():
        tag_manifest = [r for r in manifest if r["tag"] == tag]
        old, new, ids, counts = interval_check(load_raw(args.tags, tag, date),
                                               calls[tag], tag_manifest, excluded, date, tag)
        base.extend(old)
        added.extend(new)
        full_ids.update(ids)
        issues.update(counts)
    report(base, added, dates, full_ids, issues, endpoint_check)


if __name__ == "__main__":
    main()
