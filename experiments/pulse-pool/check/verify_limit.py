"""Exact finite-panel monotone confidence bound and threshold checks (stdlib only)."""

import argparse
import csv
import hashlib
import itertools as it
import json
from collections import Counter, defaultdict
from fractions import Fraction as F
from math import lcm
from pathlib import Path

BLIND_PIN = "f57d36d269f66cd6ba9d4fc2741bf4c6d04beeda2c12b7e1e98255defb882147"
TICKS = 10**12
EPS = 10**4
PERMS = tuple(it.permutations(range(6), 3))
NAMES = tuple("p" + "".join(map(str, p)) for p in PERMS)


def load(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def tick(s):
    x = F(s) * TICKS
    assert x.denominator == 1, (s, x)
    return x.numerator


def construct(refs, blind):
    assert hashlib.sha256(blind.read_bytes()).hexdigest() == BLIND_PIN
    references = [
        r
        for r in load(refs)
        if (r["label"], r["link"], r["reader"]) == ("E", "AC", "W")
    ]
    assert len(references) == 110 and len({r["row"] for r in references}) == 110
    # Rebuild exact reference weights without using saved floating rates.
    days = {r["day"] for r in references}
    files = defaultdict(set)
    cases = defaultdict(set)
    nref = Counter()
    for r in references:
        d, f, k = r["day"], r["file"], r["case"]
        files[d].add(f)
        cases[d, f].add(k)
        nref[d, f, k] += 1
    assert len(days) == 7
    scores = {int(r["row"]): r for r in load(blind)}
    assert len(scores) == 520
    attempts = []
    for r in references:
        row = int(r["row"])
        truth = tuple(map(int, r["truth"]))
        assert truth in PERMS
        d, f, k = r["day"], r["file"], r["case"]
        refweight = F(1, len(days) * len(files[d]) * len(cases[d, f]) * nref[d, f, k])
        assert F(r["weight"]) == refweight
        values = [tick(scores[row][p]) for p in NAMES]
        for omit in range(6):
            ordered = sorted(
                ((value, p) for p, value in zip(PERMS, values) if omit not in p),
                key=lambda q: (-q[0], q[1]),
            )
            assert len(ordered) == 60
            best, winner = ordered[0]
            margin = best - ordered[1][0]
            complete = omit not in truth
            valid = margin > EPS
            cls = (
                "correct"
                if complete and valid and winner == truth
                else "wrong"
                if complete and valid
                else "missing"
                if valid
                else "ambiguous"
            )
            attempts.append(
                {
                    "id": (row, omit),
                    "day": d,
                    "file": f,
                    "case": k,
                    "ref": r["u"],
                    "weight": refweight / 3,
                    "complete": complete,
                    "valid": valid,
                    "kind": cls,
                    "score": best,
                    "margin": margin,
                }
            )
    assert len(attempts) == 660 and len({a["id"] for a in attempts}) == 660
    assert all(
        sum(a["weight"] for a in attempts if a["complete"] == flag) == 1
        for flag in (False, True)
    )
    return attempts


def witness(attempts, path):
    lookup = {a["id"]: a for a in attempts}
    rows = load(path)
    assert rows
    prices = {(F(r["f"]), F(r["b"]), int(r["scale"])) for r in rows}
    assert len(prices) == 1
    f, b, scale = prices.pop()
    assert f >= 0 and b >= 0 and scale > 0
    outgoing = defaultdict(F)
    incoming = defaultdict(F)
    mass = F(0)
    for row in rows:
        source = (int(row["source"]), int(row["omit"]))
        other = (int(row["other"]), int(row["drop"]))
        amount = F(int(row["units"]), scale)
        a = lookup[source]
        z = lookup[other]
        assert (
            amount > 0 and a["kind"] == "correct" and z["kind"] in ("missing", "wrong")
        )
        assert (
            a["valid"]
            and z["valid"]
            and z["score"] >= a["score"]
            and z["margin"] >= a["margin"]
        ), row
        outgoing[source] += amount
        incoming[other] += amount
        mass += amount
    for k, value in outgoing.items():
        assert value <= lookup[k]["weight"], (k, value, lookup[k])
    for k, value in incoming.items():
        assert value <= lookup[k]["weight"] * (
            f if lookup[k]["kind"] == "missing" else b
        ), (k, value, lookup[k])
    correct_total = sum(a["weight"] for a in attempts if a["kind"] == "correct")
    unmatched = correct_total - mass
    assert unmatched >= 0
    bound = unmatched + f * F(1, 10) + b * F(1, 20)
    print(
        "Witness:",
        len(rows),
        "edges,",
        len(outgoing),
        "correct vertices,",
        len(incoming),
        "error vertices; prices",
        f,
        b,
        "mass",
        mass,
        "unmatched",
        unmatched,
        "upper bound",
        bound,
        float(bound),
    )
    return bound, {
        "edges": len(rows),
        "sources": len(outgoing),
        "errors": len(incoming),
        "f": str(f),
        "b": str(b),
        "scale": scale,
        "matched": str(mass),
        "unmatched": str(unmatched),
        "upper": str(bound),
    }


def corner_rules(attempts, path):
    grouped = defaultdict(list)
    weights = {}
    for row in load(path):
        rule = row["rule"]
        w = F(row["weight"])
        assert w >= 0
        if rule in weights:
            assert weights[rule] == w
        weights[rule] = w
        grouped[rule].append((int(row["score_ticks"]), int(row["margin_ticks"])))
    assert sum(weights.values()) == 1
    expected = {k: F(0) for k in ("correct", "missing", "wrong")}
    results = {}
    for rule, corners in grouped.items():
        accepted = [
            a
            for a in attempts
            if a["valid"]
            and any(a["score"] >= s and a["margin"] >= m for s, m in corners)
        ]
        totals = {
            k: sum(a["weight"] for a in accepted if a["kind"] == k) for k in expected
        }
        for k, v in totals.items():
            expected[k] += weights[rule] * v
        results[rule] = {
            "weight": str(weights[rule]),
            "corners": len(corners),
            "accepted": len(accepted),
            **{k: str(v) for k, v in totals.items()},
        }
        print(
            "Rule",
            rule,
            "mixture weight",
            weights[rule],
            len(corners),
            "corners",
            len(accepted),
            "accepted",
            totals,
        )
    assert expected["missing"] <= F(1, 10) and expected["wrong"] <= F(1, 20)
    print("Mixture expectation", expected)
    return expected, results


def reweight(attempts):
    unique = {a["id"][0]: a for a in attempts}
    days = {a["day"] for a in unique.values()}
    files = defaultdict(set)
    cases = defaultdict(set)
    nref = Counter()
    for a in unique.values():
        d, f, k = a["day"], a["file"], a["case"]
        files[d].add(f)
        cases[d, f].add(k)
        nref[d, f, k] += 1
    result = []
    for a in attempts:
        d, f, k = a["day"], a["file"], a["case"]
        result.append(
            {
                **a,
                "weight": F(
                    1, 3 * len(days) * len(files[d]) * len(cases[d, f]) * nref[d, f, k]
                ),
            }
        )
    assert all(
        sum(a["weight"] for a in result if a["complete"] == flag) == 1
        for flag in (False, True)
    )
    return result


def weighted_units(attempts):
    scale = lcm(*(a["weight"].denominator for a in attempts))
    rows = []
    for a in attempts:
        if a["valid"]:
            w = a["weight"] * scale
            assert w.denominator == 1
            rows.append({**a, "units": w.numerator})
    return scale, rows


def admissible(c, f, b, scale):
    return f * 10 <= scale and b * 20 <= scale


def record(c, f, b, n, scale, **extra):
    return {
        "correct": str(F(c, scale)),
        "missing": str(F(f, scale)),
        "wrong": str(F(b, scale)),
        "accepted_count": n,
        **extra,
    }


def scalar(attempts, field):
    scale, eligible = weighted_units(attempts)
    groups = defaultdict(list)
    for a in eligible:
        groups[a[field]].append(a)
    c = f = b = n = 0
    best = None
    best_key = None
    needed = None
    needed_key = None
    largest = None
    for prefix, value in enumerate([None, *sorted(groups, reverse=True)]):
        for a in groups.get(value, ()):
            c += a["units"] if a["kind"] == "correct" else 0
            f += a["units"] if a["kind"] == "missing" else 0
            b += a["units"] if a["kind"] == "wrong" else 0
            n += 1
        v = record(c, f, b, n, scale, groups=prefix, last_value_ticks=value)
        if admissible(c, f, b, scale):
            largest = v
            k = (c, -f, -b, -n, -prefix)
            if best_key is None or k > best_key:
                best, best_key = v, k
        if 2 * c >= scale and 20 * b <= scale:
            k = (f, b, -c, prefix)
            if needed_key is None or k < needed_key:
                needed, needed_key = v, k
    return {
        "best": best,
        "largest_feasible_prefix": largest,
        "minimum_missing_at_half_correct": needed,
        "prefixes": len(groups) + 1,
    }


def rectangle(attempts):
    scale, eligible = weighted_units(attempts)
    scores = defaultdict(list)
    margin_values = sorted({a["margin"] for a in eligible}, reverse=True)
    indices = {m: i for i, m in enumerate(margin_values)}
    for a in eligible:
        scores[a["score"]].append(a)
    bins = [[0, 0, 0, 0] for _ in margin_values]
    class_index = {"correct": 0, "missing": 1, "wrong": 2}
    best = record(0, 0, 0, 0, scale, score_ticks=None, margin_ticks=None)
    best_key = (0, 0, 0, 0)
    needed = None
    needed_key = None
    tested = 1
    for score in sorted(scores, reverse=True):
        for a in scores[score]:
            item = bins[indices[a["margin"]]]
            item[class_index[a["kind"]]] += a["units"]
            item[3] += 1
        c = f = b = n = 0
        for margin, (dc, df, db, dn) in zip(margin_values, bins):
            c += dc
            f += df
            b += db
            n += dn
            tested += 1
            if admissible(c, f, b, scale):
                k = (c, -f, -b, -n)
                if k > best_key:
                    best_key = k
                    best = record(
                        c, f, b, n, scale, score_ticks=score, margin_ticks=margin
                    )
            if c * 2 >= scale and b * 20 <= scale:
                k = (f, b, -c, n)
                if needed_key is None or k < needed_key:
                    needed_key = k
                    needed = record(
                        c, f, b, n, scale, score_ticks=score, margin_ticks=margin
                    )
    return {
        "best": best,
        "minimum_missing_at_half_correct": needed,
        "rectangles": tested,
    }


def held_date(attempts, field):
    totals = defaultdict(F)
    counts = Counter()
    thresholds = []
    for day in sorted({a["day"] for a in attempts}):
        train = [
            a
            for a in reweight([a for a in attempts if a["day"] != day])
            if not a["complete"]
        ]
        items = sorted(train, key=lambda a: (a[field], a["id"]))
        acc = F(0)
        cut = None
        for a in items:
            acc += a["weight"]
            if cut is None and acc >= F(95, 100) - F(1, 10**12):
                cut = a[field]
        assert acc == 1 and cut is not None
        thresholds.append((day, cut))
        for a in attempts:
            if a["day"] == day and a["valid"] and a[field] - cut > EPS:
                totals[a["kind"]] += a["weight"]
                counts[a["kind"]] += 1
    return {
        "thresholds": thresholds,
        **{k: str(totals[k]) for k in ("correct", "missing", "wrong")},
        "raw_counts": {k: counts[k] for k in ("correct", "missing", "wrong")},
    }


def compare_bounds(attempts, path):
    cached = {}
    count = 0
    for r in load(path):
        field = "score" if r["stat"] == "best" else r["stat"]
        omit = r["omit"]
        key = field, omit
        if key not in cached:
            block = (
                attempts
                if omit == "none"
                else reweight([a for a in attempts if a["day"] != omit])
            )
            cached[key] = block, scalar(block, field)
        block, result = cached[key]
        assert (
            int(r["opportunities"]) == sum(a["complete"] for a in block)
            and int(r["prefixes"]) == result["prefixes"]
        )
        decision = {
            "cap": "best",
            "last": "largest_feasible_prefix",
            "need50": "minimum_missing_at_half_correct",
        }[r["decision"]]
        selected = result[decision]
        if selected is None:
            assert all(
                r[k] == "unattainable"
                for k in (
                    "groups",
                    "min_in",
                    "correct",
                    "bad",
                    "false",
                    "correct_n",
                    "bad_n",
                    "false_n",
                )
            )
            count += 1
            continue
        assert (
            int(r["groups"]) == selected["groups"]
            and tick(r["min_in"]) == selected["last_value_ticks"]
        )
        accepted = [
            a for a in block if a["valid"] and a[field] >= selected["last_value_ticks"]
        ]
        for a, b in (("correct", "correct"), ("bad", "wrong"), ("false", "missing")):
            assert abs(F(r[a]) - F(selected[b])) <= F(1, 10**12), (
                key,
                r["decision"],
                a,
                r[a],
                selected[b],
            )
            assert int(r[a + "_n"]) == sum(z["kind"] == b for z in accepted)
        count += 1
    print(count, "published scalar sweep rows agree")


def compare_rectangle(attempts, result, path):
    import ast

    lines = path.read_text().splitlines()
    scale = int(next(s.split()[1] for s in lines if s.startswith("Denominator ")))
    row = next(s for s in lines if s.startswith("Best two simultaneous cutoffs "))
    score, margin, c, b, f = ast.literal_eval(row[row.index("(") :])
    selected = [
        a
        for a in attempts
        if a["valid"] and a["score"] >= score and a["margin"] >= margin
    ]
    actual = {
        k: sum(a["weight"] for a in selected if a["kind"] == k)
        for k in ("correct", "wrong", "missing")
    }
    assert actual == {
        "correct": F(c, scale),
        "wrong": F(b, scale),
        "missing": F(f, scale),
    }
    assert (
        actual["correct"] == F(result["best"]["correct"])
        and actual["wrong"] <= F(1, 20)
        and actual["missing"] <= F(1, 10)
    )
    print("Published rectangle reaches same optimal correct rate:", actual)


def run(refs, blind, wit, corners, out, bounds=None, joint=None):
    rows = construct(refs, blind)
    print(
        len(rows),
        "five-member attempts;",
        sum(a["valid"] for a in rows),
        "nonambiguous; complete and incomplete weights both exactly 1",
    )
    upper, proof = witness(rows, wit)
    lower, mixture = corner_rules(rows, corners)
    assert lower["correct"] == upper, (lower, upper)
    print("Exact upper and lower bounds coincide:", upper, float(upper))
    summary = {
        "input_hashes": {
            name: hashlib.sha256(path.read_bytes()).hexdigest()
            for name, path in [
                ("references", refs),
                ("blind", blind),
                ("witness", wit),
                ("corners", corners),
            ]
        },
        "trials": len(rows),
        "unambiguous": sum(a["valid"] for a in rows),
        "witness": proof,
        "mixture_rules": mixture,
        "mixture_expectation": {k: str(v) for k, v in lower.items()},
    }
    for field in ("score", "margin"):
        result = scalar(rows, field)
        result["held_date"] = held_date(rows, field)
        result["leave_date_out"] = {
            day: scalar(reweight([a for a in rows if a["day"] != day]), field)["best"]
            for day in sorted({a["day"] for a in rows})
        }
        summary[field] = result
        print(
            field,
            "maximum under budgets",
            result["best"],
            "minimum missing at half correct",
            result["minimum_missing_at_half_correct"],
        )
    summary["rectangle"] = rectangle(rows)
    print("Rectangle", summary["rectangle"])
    if bounds:
        compare_bounds(rows, bounds)
    if joint:
        compare_rectangle(rows, summary["rectangle"], joint)
    out.write_text(json.dumps(summary, indent=2) + "\n")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("references", "blind", "witness", "corners", "out"):
        p.add_argument(name, type=Path)
    p.add_argument("--bounds", type=Path)
    p.add_argument("--joint", type=Path)
    a = p.parse_args()
    run(a.references, a.blind, a.witness, a.corners, a.out, a.bounds, a.joint)


if __name__ == "__main__":
    main()
