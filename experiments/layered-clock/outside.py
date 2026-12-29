"""Coverage and angular contradictions across all 158 common-order candidates."""

from fractions import Fraction as F
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from acoustic import features, assess, slice4
from angle import delays, usable, measured_chord, check_ranges
from outside_data import requested
from slices import centres, digest
from rival import alternatives, triples, chord, layered_bad
from study import load


def facts(keys, w):
    values = {}
    for key in sorted(keys):
        primary = slice4(w, *key)
        level, ncc = features(primary)
        tests = assess(level, ncc)
        for shift in (-13700, 13700):
            data = slice4(w, key[0], key[1], key[2] + shift)
            tests[shift] = assess(*features(data))["sides"]
        ray = usable(level, delays(primary), "primary")
        extra = []
        if ray is not None:
            options, _ = alternatives(primary)
            extra = list(triples(options, "primary", 208000))
            assert ray in extra
        values[key] = tests, ray, extra
    return values


def counts(rows, group, scores, dates):
    totals = [sum(rows[j].day == d for j in group) for d in dates]
    out = {"pairs": len(group), "total_by_day": totals}
    for label in ["sides", "all", "strict", "early", "late", "measured", "bad", "robust"]:
        hit = [j for j in group if scores[j][label]]
        out[label] = dict(n=len(hit), dates=[sum(rows[j].day == d for j in hit) for d in dates])
    return out


def difference(one, two, label):
    deltas = []
    for n, m, s, t in zip(
        one["total_by_day"],
        two["total_by_day"],
        one[label]["dates"],
        two[label]["dates"],
        strict=True,
    ):
        if min(n, m) > 0:
            deltas.append(F(s, n) - F(t, m))
    if not deltas:
        return {"days": 0}
    mean = sum(deltas) / len(deltas)
    return dict(
        days=len(deltas),
        gain_or_tie=sum(x >= 0 for x in deltas),
        shortfall10=sum(x <= F(-1, 10) for x in deltas),
        equal_day_points=round(float(100 * mean), 6),
        points=[round(float(100 * z), 6) for z in deltas],
        omit_points=[round(float(100 * (sum(deltas) - z) / (len(deltas) - 1)), 6) for z in deltas]
        if len(deltas) > 1
        else [],
    )


def evaluate(rows, signals):
    original = {i for i, r in enumerate(rows) if r.parent}
    extra = {i for i, r in enumerate(rows) if r.strict and not r.parent}
    positive = {i for i in extra if any(rows[i].feasible)}
    assert (len(original), len(extra), len(positive)) == (47, 111, 48)
    assert not (
        {q for i in original for q in rows[i].keys} & {q for j in extra for q in rows[j].keys}
    )
    dates = sorted({r.day for r in rows})
    clean = set()
    seen = set()
    for i, r in enumerate(rows):
        if r.keys.isdisjoint(seen):
            seen.update(r.keys)
            clean.add(i)
    scores = {}
    for i in sorted(original | extra):
        items = [signals[k] for k in centres(rows[i])]
        checks = {k: all(x[0][k] for x in items) for k in ("sides", "all", "strict")}
        checks.update(
            {"early": all(x[0][-13700] for x in items), "late": all(x[0][13700] for x in items)}
        )
        use = 0
        veto = False
        stress = False
        for j in range(4):
            (_, a, x), (_, b, y) = items[2 * j : 2 * j + 2]
            if a is not None and b is not None:
                use += 1
                direct = check_ranges(rows[i], j, measured_chord(a, b, "primary"))
                robust = layered_bad(rows[i], j, chord(x, y, 506000))
                veto |= bool(direct)
                stress |= bool(robust)
        scores[i] = dict(**checks, measured=use > 0, bad=veto, robust=stress)
    out = {"dates": dates}
    for name, subset in [("all", set(range(len(rows)))), ("nonoverlap", clean)]:
        output = {
            k: counts(rows, g & subset, scores, dates)
            for k, g in [("original", original), ("other", extra), ("admissible", positive)]
        }
        output["contrasts"] = {
            k: difference(output["original"], output["other"], k)
            for k in ["sides", "all", "strict"]
        }
        out[name] = output
    d = out["all"]["contrasts"]["sides"]
    out["coverage_gate"] = (
        d["days"] == 3
        and d["gain_or_tie"] >= 2
        and d["equal_day_points"] >= 0
        and not out["all"]["other"]["early"]["n"]
        and not out["all"]["other"]["late"]["n"]
    )
    out["contradiction_gate"] = out["all"]["admissible"]["robust"]["n"] > 0
    return out, scores


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 5:
        raise SystemExit("outside.py PARENT NAVIGATION AUDIO EXTERNAL_JSON")
    p, n, w, o = map(Path, sys.argv[1:])
    if o.resolve().is_relative_to(HERE.parents[1]):
        raise SystemExit("External output required")
    rows = load(p, n)
    pin = digest(requested(rows), w)
    keys = {k for r in rows if r.strict for k in centres(r)}
    results, _ = evaluate(rows, facts(keys, w))
    results["input"] = list(pin)
    with o.open("x") as f:
        f.write(json.dumps(results, sort_keys=True, indent=2) + "\n")
    print("Coverage", results["coverage_gate"], "challenge", results["contradiction_gate"])
    print(results["all"]["contrasts"]["sides"])
