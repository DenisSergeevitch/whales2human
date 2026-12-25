"""Held-out date tests and explicitly retrospective controls."""

from collections import defaultdict
from fractions import Fraction as Q
from statistics import mean

from curves import (
    check_perm,
    fit,
    groups,
    scale,
    transform,
    value,
)


def report(rows, steps, clip=True):
    """Unmodified #88 comparators. Quarter is not clipped."""
    daily = defaultdict(lambda: [0, 0, 0, 0, 0])
    for r, s in zip(rows, steps, strict=True):
        a = daily[r.day]
        a[0] += 1
        a[1] += abs(r.r)
        a[2] += abs(r.repeat - r.y)
        a[3] += abs(r.r - Q(r.x, 4))
        a[4] += r.loss(s, clip)
    daily = dict(sorted(daily.items()))
    a = [[Q(z, v[0] * 1000) for z in v[1:]] for v in daily.values()]
    base, repeat, quarter, mae = map(mean, zip(*a, strict=True))
    gain = base - mae
    assert gain == Q(value(rows, steps, clip), scale(rows)[1])
    g = [u[0] - u[-1] for u in a]
    drop = [(sum(g) - t) / (len(g) - 1) for t in g] if len(g) > 1 else []
    return dict(
        n=len(rows),
        n_dates=len(g),
        base_ms=float(base),
        repeat_ms=float(repeat),
        quarter_ms=float(quarter),
        mae_ms=float(mae),
        gain_ms=float(gain),
        gain_vs_best_ms=float(min(base, repeat, quarter) - mae),
        gain_exact=str(gain),
        wins=sum(t > 0 for t in g),
        row_weighted_ms=float(sum(v[1] - v[-1] for v in daily.values()) / len(rows) / 1000),
        drop_ms=list(map(float, drop)),
        dates={
            day: dict(
                n=v[0],
                base_us=v[1],
                model_total_us=float(v[-1]),
                gain_ms=float(t),
                metrics_ms=list(map(float, z)),
            )
            for (day, v), t, z in zip(daily.items(), g, a, strict=True)
        },
    )


def reuse_witness(rows, anchor=True):
    """Feasible lower bound with known answers. No optimality assertion."""
    p = list(range(len(rows)))
    seen = set()
    best = -1
    for _ in range(32):
        if tuple(p) in seen:
            break
        seen.add(tuple(p))
        check_perm(rows, p, reuse=True, lead=0)
        bank = transform(rows, p)
        f = fit(bank, anchor=anchor)
        assert f.numerator >= best
        if f.numerator > best:
            best = f.numerator
            witness = p.copy()
            steps = f.steps
        # A fitted value exists for each used donor. Unused cues may receive
        # an arbitrary monotone extension. Insert an explicit zero if anchored.
        curve = {r.x: z for r, z in zip(bank, f.steps, strict=True)}
        if anchor:
            curve[0] = 0
        init = curve[min(curve)]
        ys = {}
        for x in sorted({r.x for r in rows} | set(curve)):
            init = curve.get(x, init)
            ys[x] = init
        for g in groups(rows):
            for k, i in enumerate(g):
                p[i] = min(g[: k + 1], key=lambda j: (rows[i].loss(ys[rows[j].x]), j != i, j))
    return witness, steps, len(seen)
