"""Attribute leverage to clock constraints, score rows, or both."""

from fractions import Fraction as F
from pathlib import Path
from dataclasses import replace
import sys
import json
from collections import Counter
import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from movement import assemble, objectives
from observations import TICKS, OFFSET, templates, raw_marks, minute_data, require, starts
from bands import Limits, extrema, backtrack
from kinematic import line_witness
from stress import METRICS


def links(raw, tol_ms):
    # cKDTree generates candidates at 1 microsecond above tolerance.
    # Final checks use exact integer differences on all 12 gaps.
    a, b = [np.asarray(t, dtype=np.int64) for _, t, _ in raw]
    b = b + OFFSET * TICKS
    q = max(a[0], b[0]) + 10860 * TICKS
    u = q + 18000 * TICKS

    def group(t, step, lo, hi):
        ids = np.arange(0, len(t) - 12, step)
        ids = ids[(t[ids] >= lo) & (t[ids + 12] < hi)]
        g = np.diff(t[ids[:, None] + np.arange(13)], axis=1)
        take = (g.min(axis=1) >= 3 * TICKS // 10) & (g.max(axis=1) <= 2 * TICKS)
        return ids[take], g[take]

    def match(ia, ma, ib, mb):
        tol = tol_ms * TICKS // 1000
        cand = cKDTree(ma).query_ball_tree(cKDTree(mb), tol + TICKS // 10**6, p=np.inf)
        pairs = [
            (int(ia[i]), int(ib[j]))
            for i, js in enumerate(cand)
            for j in js
            if max(abs(ma[i] - mb[j])) <= tol
        ]
        da, db = Counter(i for i, _ in pairs), Counter(j for _, j in pairs)
        unique = [(i, j) for i, j in pairs if da[i] == db[j] == 1]
        return [(i, j) for i, j in unique if all(k == j or abs(k - j) >= 13 for _, k in unique)]

    found = []
    sizes = []
    for lo, hi in [(q + 60 * TICKS, u), (u + 60 * TICKS, min(a[-1], b[-1]) - 60 * TICKS)]:
        ia, ma = group(a, 13, lo, hi)
        ib, mb = group(b, 1, lo, hi)
        keep = match(ia, ma, ib, mb)
        require(not match(ia, ma[:, ::-1], ib, mb), "reversed control")
        found.extend(keep)
        sizes.append(len(keep))
    require(sizes == ([22, 20] if tol_ms == 5 else [21, 20]), "source links")
    return [[(i + k, j + k) for k in range(13)] for i, j in found], sizes


def record(raw, mapping):
    if len(set(mapping.values())) != len(mapping):
        raise ValueError("repeated key")
    items = sorted(mapping)
    values = starts(raw, [[ij] for ij in items])
    return [replace(e, key=mapping[ij]) for e, ij in zip(values, items, strict=True)]


def sources(runs, subset):
    return {p: k for k, run in enumerate(runs, 1) if k in subset for p in run}


def more(raw, runs, chosen, extra):
    obs = {runs[k - 1][0]: k for k in chosen}
    for i, p in enumerate(extra, 1):
        obs.setdefault(p[0], -i)
    return record(raw, obs)


def describe(events, weights, q=Limits(), track=True):
    if any(s.a <= r.a or s.b <= r.b for r, s in zip(events, events[1:])):
        return {"unordered": True, "n": len(events)}
    ans = extrema(events, weights, q, positive_only=True)
    vertical = [
        max(
            [
                abs(getattr(s, z) - getattr(r, z)) / (getattr(s, t) - getattr(r, t))
                for r, s in zip(events, events[1:])
            ]
            + [F(0)]
        )
        for t, z in (("a", "za"), ("b", "zb"))
    ]
    vertical[1] /= 1 + F(q.ppm, 10**6)
    out = {
        "n": len(events),
        "max_vertical": [float(x) for x in vertical],
        "feasible": ans is not None,
    }
    if ans:
        signs = ans.pop("role")
        out.update(
            bounds=ans,
            forced=[sum(1 for k, s in signs.items() if k > 0 and s == label) for label in (1, -1)],
            names={k: v for k, v in signs.items() if v and k > 0},
        )
        if track:
            ok = {}
            for key, w in weights.items():
                low, labels, corr = backtrack(events, w, -1, q)
                require(low == ans[key][0], "projection")
                ok[key] = line_witness(events, labels, corr, q.v, q.c, q.h) is not None
            out["low_witness"] = ok
    return out


def threshold(obs, weights):
    out = {}
    for name, w in weights.items():
        lo, hi = F(50), F(100)

        def lower(ppm):
            return extrema(obs, {name: w}, Limits(ppm=ppm))[name][0]

        require(lower(lo) > 0 and lower(hi) <= 0, "unexpected endpoints")
        for _ in range(20):
            mid = (lo + hi) / 2
            if lower(mid) > 0:
                lo = mid
            else:
                hi = mid
        v, role, corr = backtrack(obs, w, -1, Limits(ppm=hi))
        require(v == lower(hi), "bound")
        out[name] = {
            "bracket": [str(lo), str(hi)],
            "ppm": [float(lo), float(hi)],
            "lower_at_endpoints": [lower(lo), v],
            "high_track": line_witness(obs, role, corr, 3) is not None,
        }
    return out


def audit_value(obs):
    base = extrema(obs, {})["role"]
    improvement = {}
    for k, old in base.items():
        if old:
            continue
        value = []
        for sign in (1, -1):
            refined = extrema(obs, {}, fixed={k: sign})["role"]
            value.append(sum(bool(v) and not base[i] and i != k for i, v in refined.items()))
        improvement[k] = value
    best = max(min(x) for x in improvement.values())
    return {
        "worst_branch_best": best,
        "best_keys": [k for k, x in improvement.items() if min(x) == best],
        "other_names_if_a_or_b": improvement,
    }


def audit(root):
    raw = raw_marks(root)
    tp = templates(raw)
    runs = tp[3]
    data = assemble(root, prepared=(raw, tp, minute_data(root)))
    obs, pairs, panels = data[:3]
    values = {}
    for name in ("all", "initial"):
        w = objectives(pairs, panels[name])
        values[name] = {k: w[k] for k in METRICS}
    weights = values["all"]
    result = {
        "full": describe(obs, weights),
        "threshold": threshold(obs, weights),
        "pivot": audit_value(obs),
    }
    omit = {}
    for removed in ((30,), (31,), (30, 31), (28, 29, 30, 31, 32), (1,), (50,)):
        key = "+".join(map(str, removed))
        remain = [e for e in obs if e.key not in removed]
        omit[key] = {}
        for name, w in values.items():
            targets = {k: {j: v for j, v in o.items() if j not in removed} for k, o in w.items()}
            first = extrema(obs, targets, include_roles=False)
            second = describe(remain, targets)
            forced = result["full"]["names"]
            lost = [k for k in forced if k not in removed and k not in second["names"]]
            omit[key][name] = {
                "n": len(targets["R"]),
                "outcome_only": first,
                "joint": second,
                "unforced_earlier": sum(k < min(removed) for k in lost),
                "unforced_later": sum(k > max(removed) for k in lost),
            }
    result["omit"] = omit
    r, s = obs[29:31]
    delta = s.delay - r.delay
    drift = (s.b - r.b) * F(1, 20000)
    result["central"] = {
        "signed_lag_change_floor_ms": float((delta - drift) * 1000),
        "min_absolute_lag_step_ms": float(max(0, abs(delta) - drift) * 1000),
        "two": describe([r, s], {}),
    }
    grouped = {}
    for tol in (5, 2):
        windows, sizes = links(raw, tol)
        original = set(range(1, 51))
        indices = sources(runs, original)

        def overlaps(w, group):
            return any(i in {a for a, _ in group} or j in {b for _, b in group} for i, j in w)

        used_a = {i for i, j in indices}
        used_b = {j for i, j in indices}
        fresh = [w for w in windows if all(i not in used_a and j not in used_b for i, j in w)]
        cases = starts(raw, windows)
        overlap = {
            "counts": sizes,
            "reversed": [0, 0],
            "any_identical_pairs": sum(bool(set(w) & indices.keys()) for w in windows),
            "shared_either": len(windows) - len(fresh),
            "within_600s": sum(min(abs(v.a - o.a) for o in obs) <= 600 for v in cases),
        }
        joint = more(raw, runs, original, windows)
        report = {
            "overlap": overlap,
            "all": describe(joint, weights),
            "no_shared_marks": describe(more(raw, runs, original, fresh), weights),
        }
        for k in (30, 31):
            rest = original - {k}
            additional = [w for w in windows if not overlaps(w, runs[k - 1])]
            report[f"without_{k}"] = {
                "other_removed": len(windows) - len(additional),
                "result": describe(more(raw, runs, rest, additional), weights),
            }
        grouped[tol] = report
    result["added"] = grouped
    dense = {}
    for name, select in (
        ("early", lambda r: r[:12]),
        ("whole", lambda r: r),
        ("last", lambda r: r[-1:]),
    ):
        refs = {}
        serial = 0
        for k, r in enumerate(runs, 1):
            for j, pair in enumerate(select(r)):
                serial += 1
                require(pair not in refs, "one pair appears in multiple stretches")
                refs[pair] = k if j == 0 else -serial
        extended = record(raw, refs)
        dense[name] = {str(v): describe(extended, weights, Limits(v=v)) for v in (3, 5)}
    result["dense"] = dense
    return result


if __name__ == "__main__":
    print(json.dumps(audit(Path(sys.argv[1])), indent=2, sort_keys=True))
