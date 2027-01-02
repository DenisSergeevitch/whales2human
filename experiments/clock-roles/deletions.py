"""Deletion budget for any of 50 stretches, without selecting a particular bad pair."""

from math import comb
from pathlib import Path
import sys
import json

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from observations import raw_marks, templates, minute_data, require
from bands import Limits, expand, backtrack
from dense import records, grouped, parts, step
from movement import assemble, objectives
from kinematic import line_witness
from certificate import verify_clock


def solve(events, parents, weights, limit=3, times=True):
    # Each active state is (number omitted, clock/range octagon). The value
    # is an attained minimum over prefixes reaching every point of the region.
    states = {(0, None): (0, (), 0)}
    for k, chunk in parts(events, parents, Limits()):
        next_values = {}

        def add(j, region, value):
            if (j, region) not in next_values or value < next_values[j, region]:
                next_values[j, region] = value

        dx = sum(d[2] for d in chunk)
        dy = sum(d[3] for d in chunk)
        reachable = {}
        for (j, region), (value, dropped, labels) in states.items():
            if j < limit and times:
                target = expand(region, dx, dy) if region is not None else None
                add(j + 1, target, (value, dropped + (k,), labels))
            for sign in (0, 1):
                pair = (region, sign)
                if pair not in reachable:
                    reachable[pair] = step(region, chunk, sign)
                r = reachable[pair]
                if r is None:
                    continue
                update = labels | (sign << k)
                w = weights.get(k, (0, 0))[sign]
                add(j, r, (value + w, dropped, update))
                if j < limit and not times:
                    add(j + 1, r, (value, dropped + (k,), update))
        states = next_values
    return [min(p for (d, r), p in states.items() if d == j) for j in range(limit + 1)]


def audit(events, parents, weights):
    reports = {}
    for mode, drop_times in (("joint", True), ("scores", False)):
        records = []
        for j, (val, skip, mask) in enumerate(solve(events, parents, weights, times=drop_times)):
            ev = [e for e in events if not drop_times or parents[e.key] not in skip]
            w = {k: v for k, v in weights.items() if k not in skip}
            fixed = {e.key: 1 - 2 * ((mask >> parents[e.key]) & 1) for e in ev}
            actual, signs, shifts = backtrack(ev, w, -1, fixed=fixed)
            verify_clock(ev, shifts)
            require(actual == val == grouped(ev, parents, Limits(), w)[0][0], "deletion optimum")
            require(sum(row[int(signs[k] == -1)] for k, row in w.items()) == val, "omission score")
            track = line_witness(ev, signs, shifts, 3)
            records.append(
                {
                    "j": j,
                    "combinations": comb(50, j),
                    "lower": val,
                    "omitted": list(skip),
                    "n": len(w),
                    "line_witness": track is not None,
                }
            )
        reports[mode] = records
    return reports


def run(root):
    raw = raw_marks(root)
    tp = templates(raw)
    data = assemble(root, (raw, tp, minute_data(root)))
    events, pairs, panels = data[:3]
    weights = objectives(pairs, panels["all"])["R-S"]
    out = {"first": audit(events, {e.key: e.key for e in events}, weights)}
    for key in ("twelve", "whole"):
        ev, group = records(raw, tp[3], key)
        out[key] = audit(ev, group, weights)
    return out


if __name__ == "__main__":
    print(json.dumps(run(Path(sys.argv[1])), sort_keys=True, indent=2))
