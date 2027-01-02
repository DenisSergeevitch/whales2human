"""Best conceivable Brier gain at the same 44 trigger pairs, even with outcome knowledge."""

from fractions import Fraction as F
from math import ceil, floor
from pathlib import Path
import sys
import json

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from observations import raw_marks, templates, minute_data, require
from forecast import scheduled, signals
from movement import assemble
from dense import grouped, records
from bands import Limits, backtrack
from certificate import verify_clock
from kinematic import line_witness

SCALE = 10**9


def savings(p, y):
    v = F(float(p))
    old = (v - y) ** 2
    return {"perfect": old, "rise_only": old * y, "double": old - (2 * v / (1 + v) - y) ** 2}


def gains(rows, indices, p):
    out = {}
    for k, tag_ids in indices.items():
        # Positive role means that a emitted. Then b is the recipient.
        for role, tag in enumerate((1, 0)):
            i = tag_ids[tag]
            for m, w in savings(p[i], rows[i].y).items():
                out.setdefault(m, {})
                out[m].setdefault(k, [None, None])[role] = w
    return out


def additional(scores, total, n):
    want = F(n, 200)
    for k, v in enumerate([F(0), *sorted(scores, reverse=True)]):
        total += v
        if total >= want:
            return k
    return None


def role_free(table, extras, n):
    optimum = sum(max(a, b) for a, b in table.values())
    return {
        "arbitrary_roles": float(optimum / n),
        "both_sides": float(sum(a + b for a, b in table.values()) / n),
        "extra_when_perfect": additional(extras, optimum, n),
    }


def envelope(events, parents, q, table, n, extras, track=False):
    bounds = []
    witness = None
    for fn in (floor, ceil):
        weights = {k: tuple(fn(v * SCALE) for v in values) for k, values in table.items()}
        limits = grouped(events, parents, q, weights)
        if limits is None:
            return None
        (low, _), (high, mask) = limits
        bounds.append((low, high))
        if fn == floor and track:
            fixed = {e.key: 1 - 2 * ((mask >> parents[e.key]) & 1) for e in events}
            actual, signs, shifts = backtrack(events, weights, 1, q, fixed)
            require(
                high == actual == sum(val[int(signs[k] == -1)] for k, val in weights.items()),
                "wrong sum",
            )
            verify_clock(events, shifts, q.ppm)
            witness = line_witness(events, signs, shifts, q.v, q.c, q.h) is not None
    least, most = bounds
    require(0 <= most[1] - least[1] <= len(table), "rounding error")
    den = n * SCALE
    extra = [additional(extras, F(v, SCALE), n) for v in (least[1], most[1])]
    return {
        "denominator": den,
        "max_num": [least[1], most[1]],
        "min_num": [least[0], most[0]],
        "max_gain_upper": most[1] / den,
        "min_gain_lower": least[0] / den,
        "below_target": 200 * most[1] < den,
        "example_at_lower_max": witness,
        "extra_change_counts": extra,
    }


def compute(root):
    raw = raw_marks(root)
    tp = templates(raw)
    x, y, seeds, runs = tp[:4]
    series = minute_data(root)
    primary = assemble(root, (raw, tp, series))
    rows, prob = scheduled(series, (x, y))
    triggers, _ = signals(raw, (x, y), rows, seeds)
    anchors = {r[0]: k for k, r in enumerate(runs, 1)}
    pairs = {}
    forced = []
    for i, ident, roles in triggers:
        (first,) = ident
        key = anchors[first]
        wearer = rows[i].wearer
        require(rows[i].time == primary[1][key][wearer].issue, "movement alignment")
        require(wearer not in pairs.setdefault(key, {}), "repeated role")
        pairs[key][wearer] = i
        if roles[1] == "recipient":
            forced.append(i)
    n = len(rows)
    eligible = {i for p in pairs.values() for i in p.values()}
    require((len(eligible), len(pairs), len(forced), n) == (88, 44, 13, 2503), "denominator")
    require(pairs.keys() == set(primary[2]["all"]), "panel changed")
    layers = {
        "first": (primary[0], {s.key: s.key for s in primary[0]}),
        **{k: records(raw, runs, k) for k in ("twelve", "whole")},
    }
    out = {"n": n, "pairs": len(pairs), "forced": len(forced)}
    for label, p in prob.items():
        values = gains(rows, pairs, p)
        score = [savings(v, r.y)["perfect"] for r, v in zip(rows, p, strict=True)]
        extras = [v for i, v in enumerate(score) if i not in eligible]
        active = sum(score[i] for i in forced)
        report = {
            "fixed13": float(active / n),
            "extra_fixed13": additional(extras, active, n),
            "no_constraints": role_free(values["perfect"], extras, n),
        }
        for layer, (events, groups) in layers.items():
            report[layer] = {}
            for rate in (50, 100):
                report[layer][str(rate)] = {
                    m: envelope(
                        events,
                        groups,
                        Limits(ppm=rate),
                        tab,
                        n,
                        extras,
                        m == "perfect" and label == "activity",
                    )
                    for m, tab in values.items()
                }
        out[label] = report
        print("verified", label, file=sys.stderr, flush=True)
    return out


if __name__ == "__main__":
    print(json.dumps(compute(Path(sys.argv[1])), sort_keys=True, indent=2))
