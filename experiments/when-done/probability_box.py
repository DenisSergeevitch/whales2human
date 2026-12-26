"""Continuous translation check on the four accepted extra rows.

An outer numerical enclosure with a conservative 1e-10 logit pad, conditional
on the fitted binary64 parameters. No continuity of the empirical CDF needed.
"""

from __future__ import annotations
from functools import lru_cache
from pathlib import Path
import argparse
import itertools as it
import json
import math
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit
import envelope as env
from endpoint import Estimate, inputs, U

ZERO = (0.0, 0.0)
ONE = (1.0, 1.0)
EDGES = (U // 4, 2 * U, 4 * U, 8 * U)
KEYS = ("own", "shift", "hard", "pooled")
PAD = 1e-10
Q = 10**16


def any_prob(rows):
    return tuple(1 - math.prod(1 - v[j] for v in rows) for j in (0, 1))


def row_bounds(row, lo, hi, origin, ro, mode, model):
    """Possible contributions to running status, activity and five end windows."""
    first = row.start
    if hi < 0 or lo >= row.end - first + 60 * U:
        return None
    opts = []
    if lo < 0 or hi >= row.end - first + 60 * U:
        opts.append([ZERO] * 7)
    for k, x in enumerate(row.clicks, 1):
        t = x - first
        next_t = row.clicks[k] - first if k < len(row.clicks) else t + 60 * U
        if lo >= next_t or hi < t or lo >= t + 60 * U:
            continue
        # Closing the upper end of the visible interval can only widen the box.
        a, b = max(0, lo - t), min(hi - t, next_t - t, 60 * U)
        if mode == "hard":
            lower, upper = float(a > U // 4), float(b > U // 4)
        else:
            # As age grows, q grows and C_k cannot grow. A later click
            # starts another case in this loop, not extrapolation of this p.
            lower = model.p(k, a, mode == "count")
            upper = model.p(k, b, mode == "count")
        assert 0 <= lower <= upper <= 1
        current = [
            (1 - upper, 1 - lower),
            (lower if a >= 2 * U else 0.0, upper if b >= 2 * U else 0.0),
        ]
        for left, right in zip((-1, *EDGES[:-1]), EDGES):
            must = x - ro > origin and left < a and b <= right
            possible = x + ro > origin and left < b and a <= right
            current.append((lower if must else 0.0, upper if possible else 0.0))
        current.append(
            (
                lower if x + ro <= origin and b < 2 * U else 0.0,
                upper if x - ro <= origin and a < 2 * U else 0.0,
            )
        )
        opts.append(current)
    assert opts
    return [(min(u[0] for u in row), max(u[1] for u in row)) for row in zip(*opts)]


def column_box(rows, org, elapsed, radii, mode, model, delay=0):
    o, i = org
    o -= delay
    length, j, k = elapsed
    t = o + length - 1
    parts = []
    own_lo = own_hi = 0
    onset_lo = onset_hi = False
    for r in rows:
        rr = env.radius((i, j), (k, r.name), radii)
        if r.role == "B":
            age = t - r.end
            own_lo += int(0 <= age - rr and age + rr < 60 * U)
            own_hi += int(0 <= age + rr and age - rr < 60 * U)
        else:
            ro = env.radius((i,), (r.name,), radii)
            lo, hi = t - r.start - rr, t - r.start + rr
            onset_lo |= lo >= 0 and hi < U
            onset_hi |= hi >= 0 and lo < U
            v = row_bounds(r, lo, hi, o, ro, mode, model)
            if v is not None:
                parts.append(v)

    def col(index):
        return any_prob([s[index] for s in parts])

    bands = []
    remain = (1.0, 1.0)
    for m in range(2, 6):
        g = col(m)
        bands.append((remain[0] * g[0], remain[1] * g[1]))
        remain = (remain[0] * (1 - g[1]), remain[1] * (1 - g[0]))
    old = tuple(math.log1p(math.fsum(z[1][j] for z in parts)) for j in (0, 1))
    own = (math.log1p(own_lo), math.log1p(own_hi))
    return (*bands, col(6), old, own, col(0), (int(onset_lo), int(onset_hi)))


def linear(weights, xs):
    assert len(weights) == len(xs)
    pairs = [
        (b * lo, b * h) if b >= 0 else (b * h, b * lo)
        for b, (lo, h) in zip(weights, xs)
    ]
    return tuple(math.fsum(q) for q in zip(*pairs))


def compared(params, live, alternative, key, optional):
    common = {
        "own": set(range(9)),
        "shift": {5, 6, 7, 8},
        "hard": {6, 8},
        "pooled": {6, 8},
    }[key]
    full = params["count"]["full"]
    other = {
        "own": [0.0] * 5 + params["count"]["base"],
        "shift": params["count"]["shift"],
        "hard": params["hard"]["full"],
        "pooled": params["pooled"]["full"],
    }[key]
    assert all(live[q] == alternative[q] for q in common)
    # The same uncertain covariate appears in both scores. Subtract its
    # coefficients before boxing it. Break all other dependencies outwards.
    b = [f - (g if j in common else 0.0) for j, (f, g) in enumerate(zip(full, other))]
    rest = [-g if j not in common else 0.0 for j, g in enumerate(other)]
    lo, hi = linear(b + rest, live + alternative)
    v, w = linear(other, alternative)
    assert max(abs(v), abs(w), abs(lo), abs(hi)) < 20
    a = 0 if optional else math.floor(Q * math.exp(v - PAD))
    b = math.ceil(Q * math.exp(w + PAD))
    d = math.ceil(Q * math.exp(hi + PAD))
    assert a >= 0 and b >= a
    # For fixed competitor score all quantities except outward rounding
    # have collapsed. An independent upward numerator is also safe.
    if v == w and not optional:
        assert a > 0
        return lo - PAD, ((b * d, a * Q),)
    return lo - PAD, ((a * d, a * Q), (b * d, b * Q))


def make_bound(model, params):
    @lru_cache(maxsize=30000)
    def partial(rows, group, e, radii):
        event = {}
        grouped = [[] for _ in KEYS]
        for org, d, is_event in group:
            width = env.radius((d[1], e[2]), (d[2], e[1]), radii)
            if d[0] + width < e[0]:
                continue
            optional = d[0] - width < e[0]
            live = column_box(rows, org, e, radii, "count", model)
            shifted = (
                column_box(rows, org, e, radii, "count", model, 10 * U)[:5] + live[5:]
            )
            alt = [live, shifted] + [
                column_box(rows, org, e, radii, m, model) for m in ("hard", "pooled")
            ]
            values = []
            for j, key in enumerate(KEYS):
                low, support = compared(params, live, alt[j], key, optional)
                values.append(low)
                grouped[j].append(support)
            if is_event and d == e:
                assert not optional
                event[org] = values
        result = []
        for terms in grouped:
            fixed = [s[0] for s in terms if len(s) == 1]
            result.append(
                (
                    sum(z[0] for z in fixed),
                    sum(z[1] for z in fixed),
                    [s for s in terms if len(s) > 1],
                )
            )
        return event, result

    def bound(clips, radii):
        panels = [(r, tuple(env.intervals(r, radii))) for r in clips]
        contributions = []
        for i, (_, group) in enumerate(panels):
            for org, e, failure in group:
                if not failure:
                    continue
                all_clips = [partial(rows, g, e, radii) for rows, g in panels]
                values = []
                for j, contrast in enumerate(all_clips[i][0][org]):
                    pieces = [p[1][j] for p in all_clips]
                    n, d = env.ratio_bound(
                        sum(p[0] for p in pieces),
                        sum(p[1] for p in pieces),
                        [z for p in pieces for z in p[2]],
                    )
                    values.append(contrast - env.log_upper(n, d) / env.Q - PAD)
                contributions.append(values)
        return len(contributions), [
            math.fsum(s) / len(s) - PAD for s in zip(*contributions)
        ]

    return bound


def run(f, x, accepted, model, params, radius=U // 50):
    bound = make_bound(model, params)
    names = [r.name for k in sorted(x) for r in x[k]]
    assert names[:-1] == sorted(accepted) and names[-1] == "c9.1"
    radii = tuple((q, radius) for q in sorted(accepted))
    leaves = {}
    out = {}
    for code in it.product("AB", repeat=len(accepted)):
        mapping = dict(zip(names, (*code, ".")))
        clips = [
            tuple(audit.apply(f[k], x[k], [mapping[r.name] for r in x[k]]))
            for k in sorted(f)
        ]
        n, v = bound(clips, radii)
        key = "".join(code) + "."
        if min(v) <= 0 and radius > 0:
            # Post-hoc interval subdivision. Repeated splits on the first
            # marked start address its effect on elapsed times in other clips.
            order = ("c2.1", "c2.1", "c2.2", "c2.3", "c8.1")
            leaf = []

            def refine(rows, widths, scores, steps):
                if min(scores) > 0 or len(steps) == len(order):
                    leaf.append(dict(steps=steps, **dict(zip(KEYS, scores))))
                    return scores
                ident = order[len(steps)]
                r = dict(widths)[ident]
                assert r % 4 == 0
                smaller = tuple(
                    (name, r // 4 if name == ident else half) for name, half in widths
                )
                children = []
                for index in (-3, -1, 1, 3):
                    offset = index * (r // 4)
                    moved = [
                        tuple(
                            audit.Row(
                                row.name,
                                row.role,
                                tuple(t + offset for t in row.clicks),
                            )
                            if row.name == ident
                            else row
                            for row in clip
                        )
                        for clip in rows
                    ]
                    nn, child = bound(moved, smaller)
                    assert nn == n
                    children.append(refine(moved, smaller, child, steps + [index]))
                return [
                    max(val, min(c[i] for c in children))
                    for i, val in enumerate(scores)
                ]

            v = refine(clips, radii, v, [])
            leaves[key] = leaf
        out[key] = {"returns": n, **dict(zip(KEYS, v))}
    return dict(
        radius=radius,
        boxes=out,
        refinement=leaves,
        lower={q: min(v[q] for v in out.values()) for q in KEYS},
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for s in ("data", "private", "gaps", "transfer"):
        ap.add_argument(s, type=Path)
    args = ap.parse_args()
    model = Estimate(g for d, g, z in inputs(args.gaps)["S19A"])
    values = run(
        *audit.read_data(args.data, args.private),
        model,
        json.loads(args.transfer.read_text())["all"]["weights"],
    )
    print(json.dumps(values, indent=2, allow_nan=False))
