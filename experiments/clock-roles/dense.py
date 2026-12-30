"""All paired marks. Distinguish deleting movement values from deleting time anchors."""

from itertools import groupby
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from bands import Limits, prepare, expand, lift, backtrack, extrema
from movement import assemble, objectives
from observations import ORIGIN, templates, raw_marks, minute_data, chain, vote, require
from leverage import record
from kinematic import line_witness
from certificate import verify_clock

OMIT = ((), (30,), (31,), (30, 31), (28, 29, 30, 31, 32))


def records(raw, runs, scope):
    lookup = {}
    parents = {}
    for key, r in enumerate(runs, 1):
        subset = r[:12] if scope == "twelve" else r[-1:] if scope == "last" else r
        for i, p in enumerate(subset):
            n = key if not i else -len(lookup) - 1
            require(p not in lookup, "duplicated pair")
            lookup[p] = n
            parents[n] = key
    events = record(raw, lookup)
    order = [k for k, _ in groupby(parents[e.key] for e in events)]
    require(order == list(range(1, len(runs) + 1)), "interleaving groups")
    return events, parents


def step(region, chunk, side):
    for _, shapes, dx, dy in chunk:
        region = lift(region, shapes[side], dx, dy)
        if region is None:
            return None
    return region


def parts(events, parents, model):
    seq, _ = prepare(events, model)
    return [(k, list(chunk)) for k, chunk in groupby(seq, key=lambda row: parents[row[0]])]


def grouped(events, parents, model, weights, fixed=None):
    # Keep both score endpoints and a realizing sequence of constant group signs.
    regions = {None: (0, 0, 0, 0)}
    for k, chunk in parts(events, parents, model):
        later = {}
        for i in (0, 1):
            if fixed and fixed.get(k) and fixed[k] != 1 - 2 * i:
                continue
            delta = weights.get(k, (0, 0))[i]
            for r, (lo, hi, u, v) in regions.items():
                shape = step(r, chunk, i)
                if shape is None:
                    continue
                lower, upper = lo + delta, hi + delta
                a, b = u | (i << k), v | (i << k)
                if shape in later:
                    x, y, p, q = later[shape]
                    if x <= lower:
                        lower, a = x, p
                    if y >= upper:
                        upper, b = y, q
                later[shape] = (lower, upper, a, b)
        if not later:
            return None
        regions = later
    low = min((x[0], x[2]) for x in regions.values())
    high = max((x[1], x[3]) for x in regions.values())
    return low, high


def online(events, parents, model):
    # advance one set with no deletion and another with exactly one. Record names
    # before permitting deletion of this query as an anchor for the NEXT query.
    clean, lost = {None}, set()
    answers = {}
    for k, chunk in parts(events, parents, model):
        new = []
        allowed = []
        for group in (clean, lost):
            success = {i: set() for i in (0, 1)}
            for i in (0, 1):
                for r in group:
                    x = step(r, chunk, i)
                    if x is not None:
                        success[i].add(x)
            allowed.append({1 - 2 * i for i, s in success.items() if s})
            new.append(success[0] | success[1])
        answers[k] = (allowed[0], allowed[0] | allowed[1])
        dx = sum(t[2] for t in chunk)
        dy = sum(t[3] for t in chunk)
        unobserved = {expand(r, dx, dy) if r is not None else None for r in clean}
        clean, lost = new[0], new[1] | unobserved
    return answers


def online_results(events, parents, tp, panels, pairs, names, ppm):
    x, y, seeds, runs, f = tp[:5]
    supported = online(events, parents, Limits(ppm=ppm))
    out = {}
    for name in ("all", "initial"):
        weights = objectives(pairs, panels[name])
        report = []
        for j in (0, 1):
            forced = {}
            misses = []
            for k in panels[name]:
                t = (
                    min(w.issue for w in pairs[k])
                    if name == "all"
                    else pairs[k][int(names[k] == 1)].issue
                )
                cutoff = t - ORIGIN - (5 if ppm == 50 else 6)
                prefix = chain(x, y, seeds, cut=cutoff)
                require(
                    [r[:12] for r in prefix[:k]] == [r[:12] for r in runs[:k]], "future anchor used"
                )
                require(
                    vote(x[x <= cutoff], y[y <= cutoff], runs[k - 1][0], "start") == f[k - 1],
                    "start vote",
                )
                candidates = supported[k][j]
                if not candidates:
                    misses.append(k)
                if len(candidates) == 1:
                    forced[k] = next(iter(candidates))
            score = {
                key: sum(m[k][int(sig == -1)] for k, sig in forced.items())
                for key, m in weights.items()
            }
            report.append(
                {
                    "n": len(panels[name]),
                    "empty": len(misses),
                    "forced": len(forced),
                    "both": len(panels[name]) - len(misses) - len(forced),
                    "agreed": sum(s == f[k - 1] for k, s in forced.items()),
                    "opposed": sum(s == -f[k - 1] for k, s in forced.items()),
                    "without_vote": sum(f[k - 1] == 0 for k in forced),
                    "score": score,
                    "ordinal": sorted(forced),
                }
            )
        out[name] = report
    return out


def trial(ev, parents, q, weights, same):
    if same:
        limits = grouped(ev, parents, q, weights)
        if not limits:
            return None
        span = [z[0] for z in limits]
    else:
        out = extrema(ev, {"score": weights}, q, include_roles=False)
        if not out:
            return None
        span = out["score"]
    examples = []
    for i, side in enumerate((-1, 1)):
        fixed = None
        if same:
            mask = limits[i][1]
            fixed = {e.key: 1 - 2 * ((mask >> parents[e.key]) & 1) for e in ev}
        score, signs, shifts = backtrack(ev, weights, side, q, fixed)
        verify_clock(ev, shifts, q.ppm)
        require(
            score == span[i] == sum(weights.get(k, (0, 0))[int(s == -1)] for k, s in signs.items()),
            "score mismatch",
        )
        check = line_witness(ev, signs, shifts, q.v, q.c, q.h)
        changes = sum(
            parents[a.key] == parents[b.key] and signs[a.key] != signs[b.key]
            for a, b in zip(ev, ev[1:])
        )
        require(not same or changes == 0, "switch while locked")
        examples.append({"track": bool(check), "changes_inside": changes})
    return {"bound": span, "examples": examples}


def dense(root):
    raw = raw_marks(root)
    tp = templates(raw)
    data = assemble(root, (raw, tp, minute_data(root)))
    obs, pairs, panels, _, _, both, first, initial = data
    weights = objectives(pairs, panels["all"])["R-S"]
    output = {}
    for scope in ("last", "twelve", "whole"):
        events, parents = records(raw, tp[3], scope)
        out = {}
        for loss in OMIT:
            name = "+".join(map(str, loss)) or "none"
            w = {k: v for k, v in weights.items() if k not in loss}
            subset = [e for e in events if parents[e.key] not in loss]
            sign_flexible = trial(subset, parents, Limits(), w, False)
            if loss:
                keep = extrema(events, {"score": w}, include_roles=False)["score"]
            else:
                keep = sign_flexible["bound"]
            out[name] = {
                "n": len(w),
                "marks": len(subset),
                "score_only": keep,
                "both": sign_flexible,
                "constant_name": trial(subset, parents, Limits(), w, True),
            }
        out["rate100"] = trial(events, parents, Limits(ppm=100), weights, True)
        out["named_fit"] = grouped(events, parents, Limits(), {}, fixed=both) is not None
        if scope == "twelve":
            out["online"] = {
                str(rate): online_results(events, parents, tp, panels, pairs, initial, rate)
                for rate in (50, 100)
            }
        output[scope] = out
        print(scope, "complete", file=sys.stderr, flush=True)
    return output


if __name__ == "__main__":
    print(json.dumps(dense(Path(sys.argv[1])), indent=2, sort_keys=True))
