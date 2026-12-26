"""Outer bounds for all translations of each candidate in its continuous box.

Assumptions: fixed ordinary tag annotation and fitted coefficients, different
clips do not touch, rows are complete, no cross-tag flags on this date. The
per-wait relaxation deliberately forgets coupling between thresholds. It can
certify a sign; it does not generally attain either outer endpoint.
"""

from __future__ import annotations

import argparse
import itertools as it
import json
import sys
from bisect import bisect_right
from fractions import Fraction
from decimal import Decimal as D, localcontext, ROUND_CEILING, ROUND_FLOOR
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit
from audit import U

Q = 10**18
MAX_JITTER = U // 50
SPECS = (("all", "both"), ("all", "published"), ("all", "strict"), ("omit", "both"))
ZERO = (4, 0, 0, 0, 0)


def radius(positive, negative, radii):
    """Cancel a shared shift exactly, then add absolute half widths."""
    if not radii:
        return 0
    return sum(abs(positive.count(i) - negative.count(i)) * r for i, r in radii if r)


def stable(rows, radii):
    # All comparisons that govern order, cluster ends, clipping and censoring
    # reduce to endpoint separation versus 0, 30 or 60 seconds.
    by_name = dict(radii)
    for a, b in it.combinations(rows, 2):
        total = by_name.get(a.name, 0) + by_name.get(b.name, 0)
        if total:
            for x, y in it.product((a.start, a.end), (b.start, b.end)):
                assert all(abs(abs(x - y) - u * U) > total for u in (0, 30, 60))
    assert max(r.end for r in rows) + MAX_JITTER < 9000 * U


def intervals(rows, radii):
    stable(rows, radii)
    ids = {x: r.name for r in rows for x in (r.start, r.end) if r.name.startswith("c")}
    for o, d, event in audit.waits(rows):
        i = ids.get(o)
        j = i if d == 60 * U else ids.get(o + d)
        yield (o, i), (d, j, i), event


def combine(left, right):
    a, b, n, j, k = left
    x, y, m, p, q = right
    return min(a, x), max(b, y), n + m, max(j, p), max(k, q)


def support(row, lo, hi, origin, e_radius, provisional):
    """Enumerate all states for one row by testing boundaries and open cells.

    lo, hi bound time minus row start. Each cut is a tick. Adjacent open
    cells have a representative just half a tick past their lower boundary.
    e_radius bounds the relative shift between this row and the B origin.
    """
    taps = tuple(x - row.start for x in row.clicks)
    if hi < 0 or lo >= taps[-1] + 60 * U:
        return {ZERO}
    points = {2 * lo, 2 * hi}
    if lo != hi:
        for cut in it.chain(
            [0, U],
            (
                x + s
                for x in (taps if provisional else taps[-1:])
                for s in (0, U // 4, 2 * U, 4 * U, 8 * U, 60 * U)
            ),
        ):
            if lo <= cut <= hi:
                points.add(2 * cut)
        points.update(z + 1 for z in list(points) if z < 2 * hi)
    out = set()
    for t in points:
        if t < 0:
            out.add(ZERO)
            continue
        onset = int(t < 2 * U)
        x = taps[bisect_right(taps, t // 2) - 1] if provisional else taps[-1]
        age = t - 2 * x
        running = age <= 2 * (U // 4) if provisional else age < 0
        if running:
            out.add((4, 0, 0, 1, onset))
            continue
        older = int(4 * U <= age < 120 * U)
        if row.start + x - e_radius <= origin:
            out.add((4, int(age < 4 * U), older, 0, onset))
        if row.start + x + e_radius > origin:
            k = sum(age > edge for edge in (U // 2, 4 * U, 8 * U, 16 * U))
            out.add((k, 0, older, 0, onset))
    assert out
    return out


def vector_set(rows, org, elapsed, radii, mode):
    o, ident = org
    e, end_id, start_id = elapsed
    t = o + e - int(mode != "published")
    pos = (ident, end_id)
    states = {ZERO}
    own_min = own_max = 0
    for row in rows:
        rr = radius(pos, (start_id, row.name), radii)
        if row.role == "B":
            age = t - row.end
            own_min += age - rr >= 0 and age + rr < 60 * U
            own_max += age + rr >= 0 and age - rr < 60 * U
        else:
            ro = radius((ident,), (row.name,), radii)
            age = t - row.start
            choices = support(row, age - rr, age + rr, o, ro, mode == "both")
            if choices != {ZERO}:
                states = {combine(a, b) for a in states for b in choices}
    return frozenset(
        (a, b, n, own, j, k)
        for a, b, n, j, k in states
        for own in range(own_min, own_max + 1)
    )


def floor_q(x):
    return int((x * Q).to_integral_value(rounding=ROUND_FLOOR))


def ceil_q(x):
    return int((x * Q).to_integral_value(rounding=ROUND_CEILING))


@lru_cache(None)
def odds(spec, state):
    """Enclose logits and exp(logits) for stored binary64 coefficients.

    Decimal precision 60, |coeff| < 10, counts < 1,000, at most nine terms.
    Pad each predictor at 1e-15 before exp and each log ratio at 1e-15.
    """
    k, b, n, own, r, on = state
    assert 0 <= n < 1000 and 0 <= own < 1000
    base, full = spec
    with localcontext() as ctx:
        ctx.prec = 60
        x = [D(int(i == k)) for i in range(4)] + [
            D(b),
            D(n + 1).ln(),
            D(own + 1).ln(),
            D(r),
            D(on),
        ]

        def weighted(beta, features):
            assert len(beta) == len(features) and all(abs(z) < 10 for z in beta)
            return sum(D.from_float(c) * v for c, v in zip(beta, features))

        p, q = weighted(base, x[5:]), weighted(full, x)
        pad = D("1e-15")
        return (
            ceil_q((p + pad).exp()),
            floor_q((q - pad).exp()),
            ceil_q((q + pad).exp()),
            floor_q((p - pad).exp()),
            ceil_q(q - p + 2 * pad),
            ceil_q(p - q + 2 * pad),
        )


def ratio_bound(common_num, common_den, terms):
    """Exact maximum ratio of positive sums over the independent finite sets."""
    p, q = 0, 1
    while True:
        x, y = common_num, common_den
        for group in terms:
            a, b = max(group, key=lambda z: z[0] * q - z[1] * p)
            x += a
            y += b
        assert x > 0 and y > 0
        if x * q <= p * y:
            return p, q
        p, q = x, y


def log_upper(p, q):
    with localcontext() as ctx:
        ctx.prec = 60
        return ceil_q((D(p) / D(q)).ln() + D("1e-15"))


def as_spec(weights, key):
    return tuple(tuple(v) for v in weights[key[0]][key[1]])


def bound_factory(weights):
    specs = [as_spec(weights, k) for k in SPECS]

    @lru_cache(maxsize=60000)
    def event_support(rows, group, elapsed, radii):
        """Partial normalizers from one clip at a fixed set of elapsed times."""
        v, vi, vj = elapsed
        result = [[] for _ in SPECS]
        for org, (d, di, dj), _ in group:
            r = radius((di, vj), (dj, vi), radii)
            if d + r < v:
                continue
            optional = d - r < v
            computed = {}
            for m, (_, mode) in enumerate(SPECS):
                if mode not in computed:
                    computed[mode] = vector_set(rows, org, elapsed, radii, mode)
                pairs = [odds(specs[m], s) for s in computed[mode]]
                if optional:
                    pairs.append((0, 0, 0, 0, 0, 0))
                result[m].append(pairs)
        compressed = []
        for row in result:
            fixed = [s[0] for s in row if len(s) == 1]
            numbers = tuple(sum(z[k] for z in fixed) for k in range(4))
            varying = [s for s in row if len(s) > 1]
            compressed.append((numbers, varying))
        return compressed

    def bounds(clips, radii):
        panels = [(rows, tuple(intervals(rows, radii))) for rows in clips]
        days = [([0, 0], []) for _ in SPECS]
        n = 0
        for rows, group in panels:
            for org, elapsed, event in group:
                if not event:
                    continue
                n += 1
                all_risk = [event_support(r, g, elapsed, radii) for r, g in panels]
                for m, (_, mode) in enumerate(SPECS):
                    inside = [
                        odds(specs[m], s)
                        for s in vector_set(rows, org, elapsed, radii, mode)
                    ]
                    total, changes = days[m]
                    varying = [s for a in all_risk for s in a[m][1]]
                    changes.append(len(varying))
                    for side in range(2):
                        j = side * 2
                        fixed = [
                            sum(a[m][0][key] for a in all_risk) for key in (j, j + 1)
                        ]
                        terms = [[(z[j], z[j + 1]) for z in s] for s in varying]
                        p, q = ratio_bound(*fixed, terms)
                        total[side] += max(s[4 + side] for s in inside) + log_upper(
                            p, q
                        )
        return n, [(-t[1], t[0]) for t, _ in days], [sum(c) for _, c in days]

    return bounds


def run(existing, extras, weights, jitter=MAX_JITTER):
    calc = bound_factory(weights)
    outputs = []
    labels = [r.name for c in sorted(extras) for r in extras[c]]
    # Using the same five radii even when a candidate is absent is harmless
    # and allows unchanged per-clip terms to be reused across assignments.
    radii = tuple((k, jitter) for k in labels)
    for roles in it.product(".AB", repeat=len(labels)):
        choose = dict(zip(labels, roles))
        clips = [
            tuple(
                audit.apply(existing[c], extras[c], [choose[r.name] for r in extras[c]])
            )
            for c in sorted(existing)
        ]
        n, span, changes = calc(clips, radii)
        outputs.append(dict(code="".join(roles), n=n, bounds=span, varying=changes))
    summary = {}
    for m, key in enumerate(SPECS):
        lo = min(outputs, key=lambda r: Fraction(r["bounds"][m][0], r["n"]))
        hi = max(outputs, key=lambda r: Fraction(r["bounds"][m][1], r["n"]))
        summary["_".join(key)] = {
            "enclosure": [
                lo["bounds"][m][0] / (Q * lo["n"]),
                hi["bounds"][m][1] / (Q * hi["n"]),
            ],
            "lower_box": lo["code"],
            "upper_box": hi["code"],
            "touches_zero": sum(
                r["bounds"][m][0] <= 0 <= r["bounds"][m][1] for r in outputs
            ),
        }
    return {
        "scale": Q,
        "specifications": SPECS,
        "jitter_ticks": jitter,
        "summary": summary,
        "boxes": outputs,
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for k in ("data", "private", "weights"):
        cli.add_argument(k, type=Path)
    args = cli.parse_args()
    existing, extras, _ = audit.read_data(args.data, args.private)
    print(
        json.dumps(
            run(existing, extras, json.loads(args.weights.read_text())), indent=2
        )
    )
