"""Score the frozen within-REC rotation comparison and its diagnostic panels."""
from collections import defaultdict
from itertools import product
import json
from pathlib import Path
from statistics import mean, median
import sys

# Isolated Python does not put the script folder on its import path.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from measure import cli, load


def fit(groups, recs, shift):
    points = []
    for rec in recs:
        focal = [c for c in groups[rec] if c.focal and c.projection[shift] is not None]
        if len(focal) >= 5:
            points.append((median(c.projection[shift] for c in focal),
                           median(c.lag for c in focal)))
    if len(points) < 3:
        return None
    x, y = zip(*points)
    center = mean(x)
    denominator = sum((a - center) ** 2 for a in x)
    if not denominator:
        return None
    return sum((a - center) * (b - mean(y)) for a, b in points) / denominator


def anchor_at(group, issue, shift):
    options = [c for c in group if c.focal and c.projection[shift] is not None
               and 0 < issue - c.end <= 30 and c.last < issue]
    return min(options, key=lambda c: (-c.start, c.line), default=None)


def opportunities(recs, groups, ends, shift, time_ordered=False):
    cases = {}
    counts = defaultdict(int)
    for rec in recs:
        others = [r for r in recs if r != rec]
        retrospective_slope = fit(groups, others, shift)
        study = []
        for target in groups[rec]:
            if not target.focal or target.projection[shift] is None:
                continue
            counts["candidate"] += 1
            anchor = anchor_at(groups[rec], target.start, shift)
            if anchor is None:
                counts["no_anchor"] += 1
                continue
            slope = retrospective_slope
            if time_ordered:
                slope = fit(groups, (r for r in others if ends[r] < target.start), shift)
            if slope is None:
                counts["no_fit"] += 1
                continue
            increment = target.projection[shift] - anchor.projection[shift]
            study.append((target, anchor, increment, slope))
        if study:
            cases[rec] = sorted(study, key=lambda case: (case[0].start, case[0].line))
    return cases, dict(counts)


def block_errors(cases, decoy):
    blocks = {}
    for rec, rows in cases.items():
        if decoy and len(rows) < 2:
            continue
        residuals = [target.lag - anchor.lag for target, anchor, _, _ in rows]
        aligned = [slope * increment for _, _, increment, slope in rows]
        scores = [mean(map(abs, residuals)),
                  mean(abs(r - a) for r, a in zip(residuals, aligned))]
        if decoy:
            scores.append(mean(abs(r - aligned[(i + shift) % len(rows)])
                               for i, r in enumerate(residuals)
                               for shift in range(1, len(rows))))
        blocks[rec] = {"n": len(rows), "mae": scores}
    return blocks


def summarize(blocks):
    n = sum(block["n"] for block in blocks.values())
    means = [mean(values) for values in zip(*(b["mae"] for b in blocks.values()))]
    omissions = {
        rec: [mean(values) for values in zip(*(b["mae"] for key, b in blocks.items()
                                             if key != rec))]
        for rec in blocks if len(blocks) > 1
    }
    verdict = "insufficient"
    if len(blocks) >= 3 and n >= 15:
        verdict = "supported" if all(values[1] < min(values[:1] + values[2:])
                                     for values in [means, *omissions.values()]) else "failed"
    return {"n": n, "recs": len(blocks), "equal_rec_mae": means, "omissions": omissions,
            "blocks": blocks, "verdict": verdict}


def keep_lines(cases, allowed):
    return {rec: kept for rec, rows in cases.items()
            if (kept := [case for case in rows if case[0].line in allowed])}


def pairs(recs, groups):
    results = {}
    counts = defaultdict(int)
    misses = []
    for rec in recs:
        calls = groups[rec]
        focal = [c for c in calls if c.focal]
        other = [c for c in calls if not c.focal]
        options = [(a, b) for a, b in product(focal, other)
                   if abs(a.start - b.start) <= 1 and abs(a.lag - b.lag) > 4]
        options.sort(key=lambda pair: (abs(pair[0].start - pair[1].start),
                                        pair[0].line, pair[1].line))
        used = set()
        credit = []
        slope = fit(groups, (r for r in recs if r != rec), 0)
        for a, b in options:
            if a.line in used or b.line in used:
                continue
            used.update((a.line, b.line))
            counts["disjoint"] += 1
            anchor = anchor_at(calls, min(a.start, b.start), 0)
            if anchor is None or slope is None:
                counts["no_anchor_or_fit"] += 1
                continue

            def costs(call):
                predicted = anchor.lag + slope * (call.projection[0] - anchor.projection[0])
                return abs(call.lag - predicted), abs(call.lag - anchor.lag), -call.level

            points = [1 if x < y else .5 if x == y else 0 for x, y in zip(costs(a), costs(b))]
            if min(points) < 1:
                misses.append({"focal": a.line, "other": b.line, "anchor": anchor.line,
                               "credit_aligned_carry_level": points})
            credit.append(points)
        if credit:
            results[rec] = {"n": len(credit), "credit": list(map(sum, zip(*credit)))}
    pooled = [sum(result["credit"][k] for result in results.values()) for k in range(3)]
    scores = [mean(result["credit"][k] / result["n"] for result in results.values())
              for k in range(3)] if results else []
    return {"counts": dict(counts), "scored": sum(result["n"] for result in results.values()),
            "credit_aligned_carry_level": pooled, "equal_rec": scores, "blocks": results,
            "miss_or_tie_count": len(misses)}, misses


def main():
    parser = cli(__doc__)
    parser.add_argument("--cases", type=Path, help="Optional private diagnostics output")
    args = parser.parse_args()
    recs, calls, ends, counts = load(
        args.s07_dir, args.retag_csv, args.s06_mat, variant=args.projection)
    groups = defaultdict(list)
    for call in calls:
        groups[call.rec].append(call)
    primary, primary_counts = opportunities(recs, groups, ends, 0)
    ordered, ordered_counts = opportunities(recs, groups, ends, 0, time_ordered=True)
    present = {target.line for rows in ordered.values() for target, *_ in rows}
    shifts = {offset: opportunities(recs, groups, ends, offset)[0] for offset in (-1, 0, 1)}
    common = set.intersection(*(set(t.line for rows in cases.values() for t, *_ in rows)
                                for cases in shifts.values()))
    sensitivity = {offset: summarize(block_errors(keep_lines(cases, common), True))
                   for offset, cases in shifts.items()}
    paired, pair_misses = pairs(recs, groups)
    output = {
        "projection": args.projection,
        "input_counts": counts,
        "primary_flow": primary_counts,
        "primary": summarize(block_errors(primary, True)),
        "time_ordered_flow": ordered_counts,
        "time_ordered": summarize(block_errors(ordered, False)),
        "retrospective_on_time_ordered": summarize(
            block_errors(keep_lines(primary, present), False)),
        "motion_offset_sensitivity": sensitivity,
        "pairs": paired,
    }
    print(json.dumps(output, indent=2, allow_nan=False))
    if args.cases:
        case_rows = {}
        for name, panel in (("primary", primary), ("time_ordered", ordered)):
            case_rows[name] = [
                {"target": t.line, "anchor": a.line, "rec": t.rec,
                 "carry_error": abs(t.lag - a.lag),
                 "aligned_error": abs(t.lag - a.lag - d * slope)}
                for rows in panel.values() for t, a, d, slope in rows
            ]
        case_rows["pair_misses_or_ties"] = pair_misses
        args.cases.write_text(json.dumps(case_rows, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
