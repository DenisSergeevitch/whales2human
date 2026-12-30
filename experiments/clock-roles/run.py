"""Timing and direction audit. Reads two pinned inputs. Writes JSON to stdout."""

from collections import Counter
from fractions import Fraction
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from clocks import (
    A,
    B,
    AMBIGUOUS,
    EMPTY,
    Model,
    affine,
    closure,
    envelope,
    integer_domain,
    masks,
    query,
    roles,
    scores,
)
from observations import templates, raw_marks, minute_data, forecast, parent_audit, starts, require

VARIANTS = {
    "primary": Model(),
    "relaxed_path": Model(c=1550, slack=60),
    "constant": Model(ppm=0),
    "double_rate": Model(ppm=100),
}


def note(name, r):
    if r == EMPTY:
        return "empty"
    if r == AMBIGUOUS:
        return "both"
    if r is None:
        return "unavailable"
    return "same" if r == name else "opposite"


def totals(names, classes):
    observed = Counter(note(n, classes[k]) for k, n in names.items() if n)
    return {i: observed[i] for i in ("same", "opposite", "both", "empty", "unavailable")}


def agreement(rows, bias, names):
    result = scores(rows, bias, lambda i, s: (0, int(s == names.get(i))))
    if not result:
        return None
    values = [v for _, v in result]
    return [min(values), max(values)]


def gain(delta, direction):
    return abs(delta) - abs(delta - direction)


def movement(subset):
    out = {"n": len(subset)}
    if not subset:
        return out
    for span in ("difference", "before"):
        for direction in (1, -1):
            entries = [gain(getattr(m, span), direction) for m in subset]
            out[f"{span}_{direction:+d}"] = {
                "sum": sum(entries),
                "mean": sum(entries) / len(entries),
                "win_tie_loss": [sum(x == s for x in entries) for s in (1, 0, -1)],
            }
    out["baseline"] = sum(m.baseline for m in subset)
    out["with_surface"] = sum(m.surfaced for m in subset)
    out["blocks"] = len({m.block for m in subset})
    return out


def joint_gains(rows, bias, minutes):
    tab = {m.key: m for m in minutes}
    results = {}
    for when in ("difference", "before"):
        for direction in (1, -1):

            def reward(k, s):
                m = tab.get(k)
                return (1, gain(getattr(m, when), direction)) if m and m.sender == s else (0, 0)

            values = scores(rows, bias, reward)
            if not values:
                return None
            ratios = [(Fraction(g, n), n, g) for n, g in values if n]
            results[f"{when}_{direction:+d}"] = {
                "correct_n": [min(n for n, _ in values), max(n for n, _ in values)],
                "empty_subset": (0, 0) in values,
                "gain_range": [[str(r), n, g] for r, n, g in (min(ratios), max(ratios))]
                if ratios
                else [],
                "attainable": [list(v) for v in sorted(values)],
            }
    return results


def blocks(st):
    groups = []
    for k, x in enumerate(st):
        if k == 0 or x.a - st[k - 1].a > 600:
            groups.append([])
        groups[-1].append(x.key)
    return groups


def case(model, st, first, both, minutes, prefix, raw, detail=False):
    rows, bias, _ = integer_domain(st, model)
    names = {m.key: m.sender for m in minutes}
    anchors = {s.key: s for s in st}
    full = roles(rows, bias)
    all_names = (both, first, names)
    stats = {
        label: {} for label in ("alone", "past", "past_one_bad", "outside_600", "retrospective")
    }
    for m in minutes:
        k = m.key
        s = anchors[k]
        seen, earlier, cut = prefix[k]
        valid = starts(raw, earlier)
        require(
            all(
                float(e.b + abs(e.b - model.centre) * Fraction(model.ppm, 10**6) + model.bias)
                <= cut + 5
                for e in [s, *valid]
            )
            or model.ppm > 50,
            "guard bound",
        )
        prior, b, _ = integer_domain([s, *[type(e)(-e.key, e.a, e.b, e.gap) for e in valid]], model)
        stats["alone"][k] = query(prior[:1], b, k)
        stats["past"][k] = query(prior, b, k) if seen else None
        stats["past_one_bad"][k] = query(prior, b, k, True) if seen else None
        nonlocal_rows, bb, _ = integer_domain(
            [e for e in st if e.key == k or abs(e.a - s.a) > 600], model
        )
        stats["outside_600"][k] = query(nonlocal_rows, bb, k)
        stats["retrospective"][k] = full[k]
    labels = {name: totals(names, c) for name, c in stats.items()}
    n = labels["past_one_bad"]
    counts = {
        "online": labels,
        "passed": n["same"] >= 21 and not (n["opposite"] or n["empty"] or n["unavailable"]),
        "retrospective_named": totals(both, full),
        "retrospective_start": totals(first, full),
        "agreement": [agreement(rows, bias, q) for q in all_names],
        "roles_50": [list(full.values()).count(i) for i in (A, B, AMBIGUOUS, EMPTY)],
        "affine": affine(rows, bias, [masks(rows, n) for n in all_names]),
    }
    extremes = closure(rows, bias)
    if extremes is not None:
        for assignment in extremes:
            envelope(rows, bias, assignment)
        counts["extreme_a_counts"] = [mask.bit_count() for mask in extremes]
    if not detail:
        return counts
    counts["blocks"] = []
    for group in blocks(st):
        reduced = [r for r in rows if r.key not in group]
        keep = {k: v for k, v in both.items() if k not in group}
        counts["blocks"].append(
            {
                "omitted": len(group),
                "joint": agreement(reduced, bias, keep),
                "directions": totals(keep, roles(reduced, bias)),
            }
        )
    counts["joint_gains"] = joint_gains(rows, bias, minutes)
    counts["movement"] = {"all": movement(minutes)}
    for name, labels in stats.items():
        counts["movement"][name] = movement([m for m in minutes if labels[m.key] == m.sender])
    counts["per_stretch"] = [
        {
            "ordinal": k,
            "endpoints": note(both[k], r) if both[k] else "no vote",
            "start": note(first[k], r) if first[k] else "no vote",
            "minute": {label: note(names[k], v[k]) for label, v in stats.items()}
            if k in names
            else None,
        }
        for k, r in full.items()
    ]
    return counts


def run(root):
    raw = raw_marks(root)
    x, y, seeds, runs, f, b, st, match = templates(raw)
    minutes, prefix = forecast(x, y, seeds, runs, f, minute_data(root))
    parent_audit(runs, minutes)
    first, both = (dict(enumerate(names, 1)) for names in (f, b))
    result = {
        "matches": match,
        "minute_cases": len(minutes),
        "prefix_surviving": sum(v[0] for v in prefix.values()),
    }
    for key, model in VARIANTS.items():
        result[key] = case(model, st, first, both, minutes, prefix, raw, key == "primary")
    return result


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("run.py INPUT_DIR")
    print(json.dumps(run(Path(sys.argv[1])), allow_nan=False, sort_keys=True, indent=2))
