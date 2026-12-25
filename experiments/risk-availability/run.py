"""Reproduce the Brier analysis from one external dialogue CSV. Outputs aggregate results only."""

import argparse
import json
import sys
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from challenge import audit
from curves import excess, monotone, shift
from forecast import MODES, evaluate, issue, report, train_fn
from levels import certificate
from samples import GOAL, SHA, gain, groups, macro, prepare
from transport import (
    best_fixed,
    budget,
    family,
    fit_weights,
    lead_threshold,
    step,
    witness,
)


def number(q):
    return {"value": float(q), "fraction": str(q)}


def signals(rows):
    gs = groups(rows)
    pairs = [(i, j) for g in gs for i, j in combinations(g, 2)]
    assert all(r.q.raw <= r.q.now for r in rows)
    h = [rows[j].q.now - rows[i].q.now for i, j in pairs]
    g = [rows[j].q.raw - rows[i].q.now for i, j in pairs]
    assert min(h) > 0 and min(g) > 0
    return dict(
        n=len(rows),
        dates=len(set(r.day for r in rows)),
        cases_clear=sum(r.q.clear for r in rows),
        misses=sum(r.y for r in rows),
        split_counts=dict(Counter(r.n1 for r in rows)),
        ties_at_mad=sum(r.x == 0 for r in rows),
        groups=len(gs),
        singleton=sum(len(b) == 1 for b in gs),
        mixed=sum(len(b) for b in gs if len({rows[i].z for i in b}) > 1),
        ordered_pairs=len(pairs),
        min_now_us=min(h),
        min_raw_us=min(g),
        min_after_b3_us=min(a - rows[i].q.gb for a, (i, j) in zip(g, pairs, strict=True)),
        flag_counts=[
            [sum(r.y for r in rows if r.z == z), sum(r.z == z for r in rows)] for z in (0, 1)
        ],
    )


def aggregate(rows, adjust):
    q = report(rows, adjust)
    return {k: q[k] for k in ("gain", "exact", "loss", "wins", "omit", "gain_clear")}


def binary(rows):
    data = signals(rows)
    base, coeff = fit_weights(rows)
    data["upper_original"] = number(base)
    data["upper_date"] = number(fit_weights(rows, by_date=True)[0])
    data["original_weights"] = {str(k): str(v) for k, v in coeff.items()}
    data["individual_weights"] = number(
        gain(rows, [r.d(r.z) if r.e * r.d(r.z) > 0 else 0 for r in rows])
    )
    data["plain"] = report(rows, *issue(rows, train_fn(rows, "plain")))
    data["raw_gain"] = number(gain(rows, [r.d(r.z) for r in rows]))
    # Optimistic selection, with reuse. No more one-to-one restriction.
    prior = [None] * len(rows)
    for g in groups(rows):
        seen = set()
        for i in g:
            r = rows[i]
            seen.add(r.z)
            prior[i] = min((r.adjust(z) for z in seen), key=lambda s: abs(r.e - s))
    data["reuse_known"] = number(gain(rows, prior))
    for free in (False, True):
        solver = family if free else best_fixed
        top = solver(rows)
        best, labels = top[:2]
        assert solver(rows, 0, "raw")[0] == (base if free else Q(data["plain"]["exact"]))
        ws = top[2] if free else None
        obj = aggregate(rows, [step(r, z, ws) for r, z in zip(rows, labels, strict=True)])
        assert Q(obj["exact"]) == best
        if free:
            obj["coefs"] = {str(k): str(v) for k, v in ws.items()}
            obj["lines"] = top[3]
        for clock in ("now", "raw"):
            h, u, v, added = lead_threshold(rows, free, clock)
            rec = dict(
                us=h,
                upper_previous=number(u) if u is not None else None,
                witness=number(v) if v is not None else None,
            )
            if h:
                assert u < GOAL <= v
                _, labels, *_ = solver(rows, h, clock)
                p = witness(rows, labels, h, clock)
                assert all(getattr(rows[p[i]].q, clock) <= r.q.now + h for i, r in enumerate(rows))
                rec["new_edges"] = [[rows[j].q.src, rows[i].q.src, rows[i].day] for i, j in added]
                if len(added) == 1:
                    i, j = added[0]
                    assert p[i] == j
                    g = next(g for g in groups(rows) if i in g)
                    rec["bits_on_critical_block"] = {
                        "original": "".join(str(rows[t].z) for t in g),
                        "assigned": "".join(str(labels[t]) for t in g),
                    }
            obj[clock] = rec
        data["weighted" if free else "fixed"] = obj
    for mode in ("swaps", "future"):
        a = budget(rows, mode)
        data[mode] = (
            None if a is None else dict(k=a[0], previous=number(a[1]), witness=number(a[2]))
        )
    return data


def shapes(rows):
    out = {}
    for name, signal in [("excess", excess), ("shift", shift)]:
        for direction in (1, -1):
            for anchor in (True, False):
                lo, hi, _, _ = certificate(rows, signal, 0, "now", direction, anchor)
                assert lo == hi
                if anchor and direction == 1:
                    assert lo == monotone(rows, signal)[1]
                out[
                    name
                    + ("_rise" if direction == 1 else "_fall")
                    + ("_zero" if anchor else "_free")
                ] = number(lo)
        lo, hi, _, _ = certificate(rows, signal)
        candidate = monotone(rows, signal, rank=True)[1]
        assert candidate <= hi
        out[name + "_joint"] = dict(
            lower=number(max(lo, candidate)), upper=number(hi), rank=number(candidate)
        )
    for label in ("calibration", "group_calibration", "flag_offset", "offset"):
        out[label] = number(gain(rows, issue(rows, train_fn(rows, label))[0]))
    return out


def curve_boundaries(rows):
    # Two threshold witnesses found during exploration. Check the attained
    # value and the exact exclusion one microsecond earlier. The two endpoint
    # comparisons prove minimality independently of how candidates were found.
    out = {}
    for clock, h in [("now", 4522291), ("raw", 2304467)]:
        previous = certificate(rows, lead=h - 1, clock=clock)
        current = certificate(rows, lead=h, clock=clock)
        assert previous[1] < GOAL <= current[0]
        at = [
            [rows[j].q.src, rows[i].q.src, rows[i].day]
            for i, j in enumerate(current[2])
            if getattr(rows[j].q, clock) - rows[i].q.now == h
        ]
        assert at
        out[clock] = dict(
            us=h,
            previous_upper=number(previous[1]),
            witness=number(current[0]),
            upper=number(current[1]),
            edges_used=at,
        )
    return out


def influence(rows, folds):
    details = {}
    for d, tr in folds.items():
        match = {r.q.src: r for r in tr}
        fixed = [r for r in rows if r.day != d]
        assert set(match) == {r.q.src for r in fixed}
        cases = {}
        for name, data in [("fixed", fixed), ("retrained", tr)]:
            shift0, rot = issue(data, train_fn(data, "plain"))
            cases[name] = dict(
                misses=sum(r.y for r in data),
                gain=float(gain(data, shift0)),
                shifted_gain=float(
                    macro(data, [r.e**2 - v for r, v in zip(data, rot, strict=True)])
                ),
                upper=float(fit_weights(data)[0]),
            )
        details[d] = dict(
            cases,
            n=len(tr),
            new=sum(r.y < match[r.q.src].y for r in fixed),
            lost=sum(r.y > match[r.q.src].y for r in fixed),
        )
    return details


def analyze(path):
    early, later, alt, folds = prepare(path)
    rs = {"early": early, "later": later, "alternate": alt}
    print("Thresholds, risks and calendars", flush=True)
    out = {"sha": SHA, "binary": {k: binary(v) for k, v in rs.items()}}
    out["influence"] = influence(early, folds)
    print("Nonlinear limits and attainability", flush=True)
    out["shapes"] = {k: shapes(v) for k, v in rs.items()}
    out["lead_excess"] = curve_boundaries(early)
    print("Held dates and transfer", flush=True)
    print("gains by mode: held seven / later six / alternate five")
    out["forecasts"] = {}
    for method in MODES:
        data = evaluate(early, later, alt, folds, method)
        print(method, *(round(s["gain"], 7) for s in data.values()), flush=True)
        out["forecasts"][method] = data
    print("Sensitivity to recording and annotation", flush=True)
    out["step"] = audit(path, early, later, alt, folds)
    assert out["step"]["main"]["summary"] == out["forecasts"]["single"]["later"]
    assert out["step"]["alternate"]["summary"] == out["forecasts"]["single"]["alternate"]
    for name, panel in {"held": "early", "later": "later", "alternate": "alternate"}.items():
        assert out["forecasts"]["plain"][name] == out["binary"][panel]["plain"]
    return out


def display(x):
    for key, panel in x["binary"].items():
        print(
            key,
            "cases, misses, groups, possible exchanges, smallest later A3 minus B3 in us:",
            panel["n"],
            panel["misses"],
            panel["groups"],
            panel["ordered_pairs"],
            panel["min_after_b3_us"],
        )
        print(
            "base / #156 / #932 ceiling",
            panel["plain"]["base"],
            panel["plain"]["loss"],
            panel["upper_original"]["value"],
        )
        for mode in ("fixed", "weighted"):
            r = panel[mode]
            print(mode, "best", r["gain"])
            for clock in ("now", "raw"):
                c = r[clock]
                if c["us"] is None:
                    print(clock, "unreachable")
                else:
                    print(
                        clock,
                        "lead us",
                        c["us"],
                        "previous and attained",
                        c["upper_previous"]["value"],
                        c["witness"]["value"],
                        c["new_edges"],
                    )
        for kind in ("swaps", "future"):
            if panel[kind]:
                print(kind, "minimum", panel[kind]["k"])
        print(
            "fixed-pair limits",
            *(
                x["shapes"][key][k]["value"]
                for k in (
                    "excess_rise_zero",
                    "excess_rise_free",
                    "excess_fall_free",
                    "shift_rise_free",
                    "group_calibration",
                )
            ),
        )
    for clock, d in x["lead_excess"].items():
        print(
            "continuous score", clock, d["us"], d["previous_upper"]["value"], d["witness"]["value"]
        )
    s = x["step"]
    print(
        "step in us, change, shared later rows", s["threshold_us"], s["change_exact"], s["shared"]
    )
    for label, r in s["views"].items():
        print(
            label,
            r["n"],
            r["misses"],
            r["dates_count"],
            r["gain"],
            r["wins"],
            min(r["omit"]),
            r["passes"],
        )
    for label in ("main", "alternate"):
        r = s[label]
        t = r["summary"]
        print(label, "loss, rotation, constant", t["loss"], t["rotated"], t["constant"])
        print("context and increment", r["context_only"], r["above_context"])
        print(
            "changed and misses",
            r["changed"],
            r["misses_changed"],
            "zero-miss date share",
            r["zero_share"],
        )
        print(
            "drop B row",
            r["worst_deleted_case"],
            r["worst_deleted_gain"],
            "rotation fraction",
            r["reference"]["fraction_exact"],
        )
    print("removing March 2 from training", s["train_drop"]["2015-03-02"])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Keep assertions enabled")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("s01", type=Path)
    p.add_argument("--out", type=Path, help="New aggregate JSON file outside the checkout")
    a = p.parse_args()
    result = analyze(a.s01)
    display(result)
    if a.out:
        with a.out.open("x") as f:
            json.dump(result, f, indent=2, sort_keys=True, allow_nan=False)
            f.write("\n")
