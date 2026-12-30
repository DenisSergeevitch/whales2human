"""Replay T-1573 and compare disjoint and shared conflict accounting."""

from fractions import Fraction as F
from math import ceil
from pathlib import Path
import sys
import json
import numpy as np
from scipy.optimize import linear_sum_assignment

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from bands import Limits, backtrack
from certificate import verify_clock
from observations import require, raw_marks, minute_data, templates, ORIGIN
from movement import assemble
from leverage import record
from dense import records, grouped
from order import restrictions, optimal
from forecast import scheduled
from budget import gains, SCALE
from kinematic import line_witness

T1573_MS = F(20000, 1400 - 15) + 2


def disjoint(values, system, rate=50):
    """Hungarian primal with separate integer dual reconstruction and verification."""
    prices = {k: tuple(ceil(v * SCALE) for v in w) for k, w in values.items()}
    left = [i for i, (a, b) in prices.items() if a > b]
    right = [i for i, (a, b) in prices.items() if b > a]
    n = max(len(left), len(right))
    w = np.zeros((n, n), dtype=np.int64)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            if system[1].get((a, b), 0) > rate:
                w[i, j] = min(prices[a][0] - prices[a][1], prices[b][1] - prices[b][0])
    rows, cols = linear_sum_assignment(w, maximize=True)
    require(list(rows) == list(range(n)), "matching index")
    chosen = [int(w[i, j]) for i, j in enumerate(cols)]
    # Solve l_i + r_m(i) = w_i,m(i) and l_j + r_m(i) >= w_j,m(i).
    # Difference constraints on the left prices. All entries are integers.
    left_dual = [0] * n
    for _ in range(n):
        for i, mate in enumerate(cols):
            for j in range(n):
                left_dual[j] = max(left_dual[j], left_dual[i] + int(w[j, mate]) - chosen[i])
    r = [0] * n
    for i, j in enumerate(cols):
        r[j] = chosen[i] - left_dual[i]
    require(min(left_dual + r) >= 0 and sum(left_dual) + sum(r) == sum(chosen), "dual objective")
    require(
        all(left_dual[i] + r[j] >= int(w[i, j]) for i in range(n) for j in range(n)),
        "dual feasibility",
    )
    gross = sum(max(v) for v in prices.values())
    best = optimal(system, rate, values, False)[0]
    require(best <= gross - sum(chosen), "capacity comparison")
    return {
        "disjoint_arcs": sum(x > 0 for x in chosen),
        "gross": gross,
        "dual": sum(left_dual) + sum(r),
        "separate_net": gross - sum(chosen),
        "shared_net": best,
    }


def depth_data(seq, tp, chosen, pairs):
    x, y, _, runs = tp[:4]
    score = {}
    for k in chosen:
        i, j = runs[k - 1][0]
        onset = ORIGIN + min(x[i], y[j])
        score[k] = []
        for side in (1, 0):
            t = seq[side]
            other = seq[1 - side]
            h = pairs[k][side]
            n = h.mark
            require(
                h.test + 1 < len(t.times) and n + 1 < len(t.times) and t.times[h.test + 1] < onset,
                "coverage",
            )
            for idx in (n, h.test):
                jx = other.times.searchsorted(t.times[idx], side="right") - 1
                require(jx >= 3 and t.times[idx] - other.times[jx] < 60, "other clock")
            jx = other.times.searchsorted(t.times[n], side="right") - 1
            z, past, target, opposite = [
                F(float(d)) for d in (t.depth[n], t.depth[n - 1], t.depth[n + 1], other.depth[jx])
            ]
            pred = 2 * z - past
            away = 10 * ((z > opposite) - (z < opposite))
            score[k].append(tuple(abs(max(0, pred + v) - target) for v in (0, away)))
    return score


def enumerate_choices(keys, system, rate):
    # Binary bitsets in a fresh order, no caller labels are inputs.
    legal = [0]
    for k in keys:
        forbid_a = sum(1 << j for (i, j), r in system[1].items() if i == k and r > rate)
        forbid_b = sum(1 << i for (i, j), r in system[1].items() if j == k and r > rate)
        # Set bits are b. Only constraints on already chosen indices apply.
        mask = sum(1 << j for j in keys if j < k)
        legal = [x for x in legal if not x & forbid_a] + [
            x | (1 << k) for x in legal if not (~x) & mask & forbid_b
        ]
    return legal


def reproduce(obs, labels, score, w):
    n = len(score)

    def avg(choice, which):
        return float(sum(pair[int(choice[k] == -1)][which] for k, pair in score.items()) / n)

    system = restrictions(obs, False, False, T1573_MS)
    count = sum(rate > 50 for rate in system[1].values())
    keys = sorted(labels)
    options = enumerate_choices(keys, system, 50)
    payments = {mask: sum(v[(mask >> k) & 1] - 10 for k, v in w.items()) for mask in options}
    adequate = [mask for mask, s in payments.items() if s >= 2 * n]
    a33 = max(s for mask, s in payments.items() if not mask & (1 << 33))
    best = max(payments.values())
    require(
        (n, count, len(options), len(adequate)) == (26, 136, 2372, 53), "T-1573 assignment count"
    )
    require(all(mask & (1 << 33) for mask in adequate), "T-1573 requires b on 33")
    compare = [avg(labels, 0), avg(labels, 1), float(best / n), float(a33 / n)]
    require(
        all(
            abs(a - b) < 1.1e-6 for a, b in zip(compare, [19.982872, 20.561536, 3.360176, 1.344413])
        ),
        "T-1573 totals",
    )
    z = disjoint(w, system)
    require(0 <= F(z["shared_net"], SCALE) - 10 * n - best <= F(n, SCALE), "depth max-flow")
    return {
        "n": n,
        "conflicts": count,
        "assignments": len(options),
        "at_least_2m": len(adequate),
        "require_b_33": True,
        "original_and_bounds": compare,
        "disjoint_upper": z["separate_net"] / SCALE / n - 10,
        "joint_upper": z["shared_net"] / SCALE / n - 10,
    }


def conditional(events, parents, model, weights):
    # Use exact common units for the depth gains. Input depths are binary64.
    unit = max(v.denominator for pair in weights.values() for v in pair)
    val = {k: tuple(int((v - 10) * unit) for v in row) for k, row in weights.items()}
    require(
        all(F(x, unit) == w - 10 for k, v in val.items() for x, w in zip(v, weights[k])),
        "depth precision",
    )
    bounds = grouped(events, parents, model, val)
    if bounds is None:
        return None
    choices = []
    outcomes = []
    for (total, mask), sense in zip(bounds, (-1, 1)):
        fixed = {e.key: 1 - 2 * ((mask >> parents[e.key]) & 1) for e in events}
        actual, who, cor = backtrack(events, val, sense, model, fixed)
        require(actual == total, "winner")
        if model.offset == 1:
            verify_clock(events, cor, model.ppm)
        else:
            for prev, curr in zip(events, events[1:]):
                require(
                    abs(cor[curr.key] - cor[prev.key]) <= F(model.ppm, 10**6) * (curr.b - prev.b),
                    "rate",
                )
        choices.append(bool(line_witness(events, who, cor, model.v)))
        outcomes.append(float(F(total, len(val) * unit)))
    # Is a name forced on 33, irrespective of the depth payments?
    possible = {s: grouped(events, parents, model, {}, fixed={33: s}) is not None for s in (1, -1)}
    return {
        "depth_gain_range": outcomes,
        "role_33": "both" if all(possible.values()) else "a" if possible[1] else "b",
        "constructed": choices,
    }


def run(root):
    raw = raw_marks(root)
    tp = templates(raw)
    seq = minute_data(root)
    obs, pairs, panels, _, _, _, _, names = assemble(root, (raw, tp, seq))
    score = depth_data(seq, tp, names, pairs)
    benefit = {k: [u - v + 10 for u, v in values] for k, values in score.items()}
    ends = record(raw, {r[11]: k for k, r in enumerate(tp[3], 1)})
    original = [e for e in ends if e.key in names]
    result = {"parent": reproduce(original, names, score, benefit)}
    views = {
        "26": (original, {e.key: e.key for e in original}),
        "50": (ends, {e.key: e.key for e in ends}),
        "twelve": records(raw, tp[3], "twelve"),
        "whole": records(raw, tp[3], "whole"),
    }
    for k, (ev, parent) in views.items():
        for ppm in (50, 100):
            result[f"depth_{k}_{ppm}"] = conditional(ev, parent, Limits(ppm=ppm), benefit)
            if k == "26":
                # Nonbinding cap for this direct-range relaxation. If the offset
                # exceeded 100 s, all signs must be equal. Shift its magnitude to
                # 50 s and reduce every distance by the same amount. This keeps
                # range differences and slack, and each depth floor still holds.
                rho = F(ppm, 10**6)
                require(
                    all(
                        1500 * (50 - rho * abs(e.b - 43200) - abs(e.delay)) - 30 >= e.gap
                        for e in ev
                    ),
                    "wide cap",
                )
                result[f"wide_{ppm}"] = conditional(
                    ev, parent, Limits(ppm=ppm, offset=100), benefit
                )
    grid, fit = scheduled(seq, tp[:2])
    ids = {(r.wearer, r.index): j for j, r in enumerate(grid)}
    lookup = {k: [ids[(tag, h.mark)] for tag, h in enumerate(pairs[k])] for k in panels["all"]}
    gain = gains(grid, lookup, fit["activity"])["perfect"]
    subset = [e for e in obs if e.key in gain]
    for ms in (20, T1573_MS):
        system = restrictions(subset, False, False, ms)
        for ppm in (50, 100):
            r = disjoint(gain, system, ppm)
            for k in ("shared", "separate"):
                r[k + "_bound"] = r[k + "_net"] / (len(grid) * SCALE)
            result[f"brier_{'main' if ms == 20 else 'parent'}_{ppm}"] = r
    return result


if __name__ == "__main__":
    print(json.dumps(run(Path(sys.argv[1])), indent=2, sort_keys=True))
