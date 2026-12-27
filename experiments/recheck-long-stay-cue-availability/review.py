"""Post-review timing, depth and encounter jackknife checks for T-3103."""

import argparse
from collections import defaultdict
from fractions import Fraction
from itertools import pairwise, permutations
import json
from math import sqrt
from pathlib import Path
from runpy import run_path
from statistics import mean


def depth_ranges(path, endpoints, origins):
    """Read depth only at the requested focal first-click timestamps."""
    depths = defaultdict(set)
    wanted = defaultdict(set)
    for tag, end in endpoints:
        wanted[tag.encode()].add(end - origins[tag])
    with path.open("rb") as source:
        next(source)
        for row in source:
            _, elapsed, tag, depth = row.split()
            name = tag[1:-1]
            if name in wanted and depth != b"NA":
                stamp = Fraction(elapsed.decode())
                if stamp in wanted[name]:
                    name = name.decode()
                    depths[name, stamp + origins[name]].add(float(depth))
    return depths


def excess(dates, flags):
    n = sum(row["rows"] for row in dates)
    return sum(weight * (row["hits"][i] - row["expected"][i])
               for row in dates for i, weight in enumerate(flags)) * 100 / n


def interval(dates, flags):
    full = excess(dates, flags)
    leave_out = [excess(dates[:i] + dates[i + 1:], flags) for i in range(len(dates))]
    n = len(dates)
    if n != 13:
        raise ValueError("The fixed t critical value requires 13 encounters")
    se = sqrt((n - 1) / n * sum((x - mean(leave_out)) ** 2 for x in leave_out))
    half = 2.1788128296634177 * se  # two-sided 95%, 12 degrees of freedom
    return [round(x, 4) for x in (full, full - half, full + half)]


def earlier_grid(runs, origins, count_grid):
    """Rebuild the parent's no-recent-cue rule on the nominal grid."""
    encounters = defaultdict(dict)
    for tag, series in runs.items():
        hunts = [r for r in series if len(r) >= 302 and
                 (not tag.startswith("sw02_254") or r[0] >= 55200)]
        if hunts:
            encounters[tag[:-1]][tag] = hunts
    rows = hits = 0
    expected = Fraction()
    for animals in encounters.values():
        for focal, other in permutations(animals, 2):
            own, companion = animals[focal], animals[other]
            lo, hi = companion[0][0], companion[-1][-1]
            starts = [r[0] for r in companion if r is not companion[0] or r[0] - origins[other] >= 480]
            for previous, current in pairwise(own):
                end = current[0]
                lower = max(lo, previous[-1] + 1200)
                if not lower <= end <= hi:
                    continue
                wide, n = count_grid(end, lower, [(s, s + 600) for s in starts])
                short, _ = count_grid(end, lower, [(s, s + 60) for s in starts])
                early = wide - short
                rows += 1
                hits += 0 in early
                expected += Fraction(len(early), n)
    return dict(rows=rows, hits=hits, expected=round(float(expected), 5),
                excess_per_100=round(float((hits - expected) * 100 / rows), 5))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("click_table", type=Path)
    args = parser.parse_args()
    checked = run_path(str(Path(__file__).with_name("check.py")))
    runs, origins = checked["parse_clicks"](args.click_table)
    summary, losses = checked["reconstruct"](runs, origins)
    depths = depth_ranges(args.click_table, {(f, e) for f, _, e, _ in losses}, origins)
    leads = []
    near_depths = []
    for focal, companion, end, _ in losses:
        starts = [r[0] for i, r in enumerate(runs[companion]) if len(r) >= 302
                  and (not companion.startswith("sw02_254") or r[0] >= 55200)]
        if starts[0] - origins[companion] < 480:
            starts = starts[1:]
        qualifying = [s for s in starts if 0 < end - s <= 600]
        if len(qualifying) != 1 or not depths[focal, end]:
            raise ValueError("Lost endpoint requires one prior hunt and observed focal depth")
        lead = end - qualifying[0]
        leads.append(lead)
        if lead <= 5:
            near_depths.extend(depths[focal, end])
    dates = list(summary["by_date"].values())
    result = {
        "lost_hit_first_click_leads_s": [round(float(x), 1) for x in sorted(leads)],
        "lost_hits_within_five_s": sum(x <= 5 for x in leads),
        "focal_first_click_depth_range_for_within_five_s_m": [
            round(x, -1) for x in (min(near_depths), max(near_depths))
        ],
        "retrospective_estimate_and_95pct_range_per_100": interval(dates, (1, 0)),
        "erosion_estimate_and_95pct_range_per_100": interval(dates, (1, -1)),
        "exclude_last_minute": earlier_grid(runs, origins, checked["count_grid"]),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
