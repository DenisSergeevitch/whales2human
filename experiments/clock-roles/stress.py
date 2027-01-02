"""Drop full time blocks, censor the future and shift behavior on both receivers."""

from collections import Counter
from fractions import Fraction
from pathlib import Path
import sys
import json

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from observations import raw_marks, templates, minute_data, starts, chain, require, ORIGIN
from movement import objectives, assemble
from run import blocks
from clocks import Model, integer_domain, query
from bands import Limits, extrema, backtrack
from kinematic import line_witness

METRICS = ("R", "R-S", "difference_in_differences")
SHIFTS = (-10, -5, -3, -1, 1, 3, 5, 10)


def overview(items):
    if not items:
        return None
    valid = [v for v in items if v is not None]
    if not valid:
        return {"infeasible": len(items)}
    return {
        "infeasible": len(items) - len(valid),
        "min_lower": min(s[0] for s in valid),
        "max_upper": max(s[1] for s in valid),
        "tie_or_below": sum(s[0] <= 0 for s in valid),
        "below": sum(s[0] < 0 for s in valid),
    }


def deletions(events, pairs, panels):
    weights = {}
    for name, keys in panels.items():
        w = objectives(pairs, keys)
        for metric in METRICS:
            weights[name + "/" + metric] = w[metric]
    results = {}
    for label, parts in [("single", [[e.key] for e in events]), ("block", blocks(events))]:
        cases = []
        for part in parts:
            inputs = [e for e in events if e.key not in part]
            out = extrema(inputs, weights, include_roles=False)
            cases.append(out)
        summary = {k: overview([r[k] if r else None for r in cases]) for k in weights}
        for k, w in weights.items():
            info = summary[k]
            if "min_lower" not in info:
                continue
            i = next(i for i, r in enumerate(cases) if r and r[k][0] == info["min_lower"])
            part = parts[i]
            inputs = [e for e in events if e.key not in part]
            score, s, err = backtrack(inputs, w, -1)
            require(score == info["min_lower"], "deletion witness")
            info.update(
                omitted=part,
                n_after=len(set(w) - set(part)),
                line=line_witness(inputs, s, err, 3) is not None,
            )
        results[label] = {"n": len(parts), "summary": summary}
        for panel in ("all", "initial"):
            results[label][panel] = [
                {
                    "removed": part,
                    "n": len(set(panels[panel]) - set(part)),
                    **{k: r[panel + "/" + k] if r is not None else None for k in METRICS},
                }
                for part, r in zip(parts, cases, strict=True)
            ]
    return results


def scenarios(events, pairs, panels):
    out = {}
    for name, keys in panels.items():
        items = {}
        for last in (False, True):
            for d in (-1, 1):
                obj = objectives(pairs, keys, last, d)
                items[("last" if last else "median") + str(d)] = extrema(
                    events, obj, include_roles=False
                )
        out[name] = {"n": len(keys), **items}
    return out


def shifted(events, pairs, panels, series):
    out = {}
    for panel in ("initial", "all"):
        keys = panels[panel]
        common = [
            k
            for k in keys
            if all(
                w.mark + min(SHIFTS) >= 3 and w.mark + max(SHIFTS) < len(tag.strokes)
                for w, tag in zip(pairs[k], series, strict=True)
            )
        ]

        def delta(k, s):
            gain = []
            for w, tag in zip(pairs[k], series, strict=True):
                f = tag.strokes
                i = w.mark + s
                med = sorted(f[i - 3 : i])[1]
                gain.append(1 if f[i] < med else -1)
            return int(gain[1] - gain[0])

        def both(x):
            return (x, -x)

        metrics = {"real": {k: both(delta(k, 0)) for k in common}}
        for t in SHIFTS:
            metrics[str(t)] = {k: both(delta(k, t)) for k in common}
            metrics["net_" + str(t)] = {k: both(delta(k, 0) - delta(k, t)) for k in common}
        metrics["eight_times_net"] = {
            k: both(sum(delta(k, 0) - delta(k, t) for t in SHIFTS)) for k in common
        }
        r = extrema(events, metrics, include_roles=False)
        if r is None:
            out[panel] = None
            continue
        val, who, shifts = backtrack(events, metrics["eight_times_net"], -1)
        require(val == r["eight_times_net"][0], "net contrast")
        out[panel] = {
            "n": len(common),
            "dropped": len(keys) - len(common),
            "ranges": r,
            "lower_track": line_witness(events, who, shifts, 3) is not None,
        }
    return out


def prefixes(data, raw, x, y, runs, seeds):
    obs, pairs, panels, _, _, both, first, initial = data
    lookup = {r[0]: n for n, r in enumerate(runs, 1)}
    outcomes = {}
    for group in ("initial", "all"):
        arms = {}
        for margin in (5, 6):
            for omit in (False, True):
                tag = f"guard{margin}_delete{int(omit)}"
                tally = Counter()
                forced = {}
                coverage = {}
                also = {}
                visible = []
                for k in panels[group]:
                    w = pairs[k]
                    t = (
                        w[int(initial[k] == 1)].issue
                        if group == "initial"
                        else min(z.issue for z in w)
                    )
                    cut = t - ORIGIN - margin
                    seen = chain(x, y, seeds, cut=cut)
                    i, j = runs[k - 1][0]
                    pre = [r for r in seen if r[0][0] < i and r[0][1] < j]
                    if not any(r[:12] == runs[k - 1][:12] for r in seen):
                        tally["unavailable"] += 1
                        continue
                    # Reconstruct the prefix from its own marks, regardless of later extension.
                    snapshots = starts(raw, [*pre, runs[k - 1]])
                    target = snapshots[-1].key
                    require(
                        all(
                            z.b + 1 + abs(z.b - 43200) * Fraction(50 if margin == 5 else 100, 10**6)
                            <= t - ORIGIN
                            for z in snapshots
                        ),
                        "cutoff",
                    )
                    require(
                        all(r[:12] == runs[lookup[r[0]] - 1][:12] for r in pre), "prefix mismatch"
                    )
                    visible.append(len(pre))
                    if margin == 6:
                        rows, bias, _ = integer_domain(snapshots, Model(ppm=100))
                        also[k] = query(rows, bias, target, omit)
                    allowed = set()
                    for skip in [None, *range(len(pre))] if omit else [None]:
                        local = [e for n, e in enumerate(snapshots) if n != skip]
                        result = extrema(local, {}, Limits(ppm=50 if margin == 5 else 100))
                        if result:
                            sign = result["role"][target]
                            if sign == 0:
                                allowed.update([1, -1])
                            else:
                                allowed.add(sign)
                        if len(allowed) == 2:
                            break
                    if not allowed:
                        tally["infeasible"] += 1
                    elif len(allowed) == 2:
                        tally["both"] += 1
                    else:
                        (sign,) = allowed
                        tally["a" if sign == 1 else "b"] += 1
                        if first[k]:
                            tally["correct" if first[k] == sign else "opposite"] += 1
                        else:
                            tally["no_vote"] += 1
                        forced[k] = sign
                for sub in (group, group + "_submerged", group + "_baseline", group + "_thin"):
                    labels = {k: s for k, s in forced.items() if k in panels[sub]}
                    scores = objectives(pairs, list(labels))
                    coverage[sub] = {
                        "n": len(labels),
                        "denominator": len(panels[sub]),
                        **{
                            key: sum(v[k][int(s == -1)] for k, s in labels.items())
                            for key, v in scores.items()
                        },
                    }
                arms[tag] = {
                    "outcomes": dict(tally),
                    "movement": coverage,
                    "forced": sorted(forced),
                    "prior_count_range": [min(visible), max(visible)],
                    "guard6_scalar_ambiguous": sum(s == 0 for s in also.values()) if also else None,
                }
        outcomes[group] = arms
    return outcomes


def stress(root):
    # Share the single raw parse across the decision, omission and shift diagnostics.
    raw = raw_marks(root)
    tp = templates(raw)
    x, y, seeds, runs, f, both, events, match = tp
    series = minute_data(root)
    data = assemble(root, prepared=(raw, tp, series))
    _, pairs, panels, _, _, _, _, _ = data
    vertical = {
        "a": max(abs((s.za - r.za) / (s.a - r.a)) for r, s in zip(events, events[1:])),
        "b_best_clock": max(
            abs((s.zb - r.zb) / (s.b - r.b)) / Fraction(100005, 100000)
            for r, s in zip(events, events[1:])
        ),
    }
    out = {"vertical_minimum": {k: float(x) for k, x in vertical.items()}}
    out["online"] = prefixes(data, raw, x, y, runs, seeds)
    print("prefixes complete", file=sys.stderr, flush=True)
    out["panels"] = scenarios(events, pairs, panels)
    out["shifted"] = shifted(events, pairs, panels, series)
    out["omissions"] = deletions(events, pairs, panels)
    return out


if __name__ == "__main__":
    print(json.dumps(stress(Path(sys.argv[1])), indent=2, sort_keys=True))
