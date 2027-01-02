"""Post-review score deletions for T-3814. Never update training or reindex time states."""

import csv
from bisect import bisect_right
from fractions import Fraction as F

import numpy as np
from ceiling import R, certify, contribution, require, tables
from forecast import B, T

SEVEN = "sw143a_Coda_7"
TARGET = F(1, 200)


def exclusions(c):
    """Dates, contributing clips, then single 2016 decisions in the frozen order."""
    cases = {}
    for x, valid in [(c.date, np.isin(c.panels, [0, 1])), (np.asarray(c.clip), c.panels >= 2)]:
        for key in sorted(set(x[valid])):
            cases[str(key)] = np.flatnonzero(valid & (x == key))
    for ordinal, i in enumerate(np.flatnonzero(c.panels == 1), 1):
        cases[f"2016-{ordinal:02d}"] = np.array([i])
    return cases


def subtract(c, p, full, ids):
    """Remove the losses, distances and exposure together, within one group."""
    require(len(ids) > 0 and len(ids) == len(set(ids)), "empty or duplicate row list")
    require(min(ids) >= 0 and max(ids) < len(c.panels), "row out of bounds")
    which = np.unique(c.panels[ids])
    require(len(which) == 1 and which[0] in range(4), "one evaluation group required")
    raw = full.copy()
    raw[:, which[0], :] -= contribution(c, p, ids)
    require(np.all(raw[:, :, 0] > 0), "no coverage after deletion")
    return raw


def clock_grid(points):
    # Even ticks are endpoints and odd ticks are the following open intervals.
    return np.array([bisect_right(points, i * (T // 5)) - 1 for i in range(151)])


def realized(c, p, rule, removed):
    """Evaluate a fixed feasible witness by direct Brier losses, without D matrices."""
    include = np.ones(len(c.panels), dtype=bool)
    include[removed] = False
    gains = [F(0)] * 4
    counts, positives = [], []
    for a in rule["feasible"]:
        h = a["state"]
        size, events = [], []
        for g in range(4):
            ix = np.flatnonzero(include & (c.panels == g) & (c.last >= h))
            require(len(ix) > 0, "empty witness group")
            value = 0
            for i in ix:
                truth = B * int(c.first[i] <= h)
                before = R * (int(p[rule["ref"], i, h]) - truth)
                after = sum(w * (int(p[k, i, h]) - truth) for k, w in enumerate(a["blend"]))
                value += before**2 - after**2
            gains[g] += F(a["mass"]) * F(value, len(ix) * (R * B) ** 2)
            size.append(len(ix))
            events.append(int((c.first[ix] <= h).sum()))
        counts.append(size)
        positives.append(events)
    return gains, counts, positives


def checked(raw, rule, ref=0):
    (bound,) = certify(raw, [rule], references=(ref,))
    lo, hi = F(bound["lower"]), F(bound["upper"])
    require(lo >= TARGET or hi < TARGET, "threshold unresolved")
    return bound


def audit(c, p, rules, private, full_rule):
    cases = exclusions(c)
    require(
        len(cases) == 75 and len(cases[SEVEN]) == 24 and (c.panels == 3).sum() == 43,
        "changed calendar",
    )
    full = tables(c, p)
    grid = clock_grid(c.points)
    grid_bounds = {"full": checked(full[grid], rules["full-grid"])}
    passing, below, restore = {}, {}, {}
    rows = []
    for name, ids in cases.items():
        raw = subtract(c, p, full, ids)
        rule = rules[name]
        bound = checked(raw, rule)
        gains, counts, positives = realized(c, p, rule, ids)
        require(min(gains) == F(bound["lower"]), "direct loss disagrees")
        rows.append([name, len(ids), bound["lower"], bound["upper"]])
        if F(bound["lower"]) < TARGET:
            group = int(c.panels[ids[0]])
            label = "2016_decision" if name.startswith("2016-") else "date" if group < 2 else "clip"
            below.setdefault(label, []).append(F(bound["upper"]))
            continue
        passing[name] = bound
        grid_bounds[name] = checked(raw[grid], rules[name + "-grid"])
        if name == SEVEN:
            back, _, _ = realized(c, p, rule, [])
            original, _, _ = realized(c, p, full_rule, ids)
            require(full_rule["ref"] == 0, "expected the original Self witness")
            require(gains[:3] == back[:3], "restoration changed other groups")
            restore = dict(
                retained=int((c.panels == 3).sum() - len(ids)),
                counts=counts,
                positives=positives,
                gains=list(map(float, gains)),
                same_rule_restored=list(map(float, back)),
                original_rule_without_clip=list(map(float, original)),
                activity=checked(raw, rules["clip7-activity"], 1),
            )
    required = set(cases) | {"clip7-activity"} | {k + "-grid" for k in grid_bounds}
    require(set(rules) == required and bool(restore), "witness inventory")
    with (private / "bounds.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["held_out", "removed", "lower", "upper"])
        writer.writerows(rows)
    return dict(
        passing=passing,
        below={k: dict(cases=len(v), max_upper=str(max(v))) for k, v in below.items()},
        tenth_second=grid_bounds,
        clip7=restore,
    )
