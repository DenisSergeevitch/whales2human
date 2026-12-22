"""A fixed-form model, inventory checks at decision time and decomposition."""

from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import combinations, groupby
from statistics import mean

import numpy as np

from curves import (
    HI,
    LO,
    check_perm,
    fit,
    groups,
    levels,
    match,
    scale,
    table,
    transform,
    value,
)
from samples import calls, select


def prefix_slots(root, transfer):
    """Eligibility seeing only the marked starts and intervals available by B2.
    Date and role assignment remain conditional on the published table.
    Never use a third click of B or a future start to decide eligibility.
    """
    available = defaultdict(list)
    for source, day, rec, role, t, gaps in calls(root, transfer):
        available[rec].append((t, source, role, day, tuple(gaps[:2])))
    known = {}
    for rec, entries in available.items():
        past = []
        counts = Counter()
        for t, series in groupby(sorted(entries), key=lambda q: q[0]):
            block = list(series)
            counts[t] = len(block)
            if len(block) == 1 and past:
                _, src, who, day, g = block[0]
                a = past[-1]
                p = next((v for v in reversed(past[:-1]) if v[2] == who), None)
                if (
                    g
                    and LO <= g[0] <= HI
                    and a[2] != who
                    and p is not None
                    and counts[p[0]] == counts[a[0]] == 1
                    and t - p[0] <= 20_000_000
                    and t - a[0] <= 5_000_000
                    and all(len(q[4]) == 2 and all(LO <= d <= HI for d in q[4]) for q in (a, p))
                    and p[0] + sum(p[4]) + 100_000 <= a[0]
                    and a[0] + sum(a[4]) + 100_000 <= t
                    and (t - a[0] > 1_000_000 or abs(g[0] - a[4][0]) > 2_000)
                ):
                    feats = (
                        g[0],
                        *p[4],
                        a[4][0],
                        t - a[0],
                        t - p[0],
                        sum(t - r[0] <= 5_000_000 for r in past),
                    )
                    key = (day, rec, src)
                    assert key not in known
                    known[key] = ((rec, a[2], who), feats, a[4][1], t + g[0], a[0] + sum(a[4]))
            past.extend(block)
    scored = select(root, transfer)
    labels = {
        (r.day, r.block[0], r.source): (r.block, r.features, r.a, r.now, r.raw) for r in scored
    }
    assert len(labels) == len(scored)
    assert known == labels
    return {
        "n": len(known),
        "by_date": dict(Counter(k[0] for k in known)),
        "absent_or_outside": len(known.keys() - labels.keys()),
        "extra_scored": len(labels.keys() - known.keys()),
    }


def gaps_after_answer(rows):
    pairs = [(i, j) for g in groups(rows) for i, j in combinations(g, 2)]

    def check(clock):
        diff = [getattr(rows[j], clock) - rows[i].now - rows[i].y for i, j in pairs]
        return dict(available_by_target=sum(d <= 0 for d in diff), min_after_target_us=min(diff))

    return dict(pairs=len(pairs), raw=check("raw"), now=check("now"))


def best_step(rows, change):
    """Exactly one signed step with the other side zero. For fixed step height
    sort each block's gains (not its residuals). Their top k suffice.
    Varying the height changes a fixed assignment's gain only at truth
    and clipping breakpoints. A maximum over assignments on each interval
    is convex, so a maximizing height occurs at an endpoint.
    """
    w, den = scale(rows)
    grid = levels(rows, True)
    gs = groups(rows)
    result = None
    for side in (1, -1):
        shifts = np.sort(grid[grid * side >= 0] * side)
        gain = table(rows, shifts * side, True)
        delta = gain.copy()
        if change:
            for g in gs:
                order = sorted(g, key=lambda i: rows[i].x * side, reverse=True)
                assert all(w[i] == w[g[0]] for i in g)
                delta[order] = np.sort(gain[g], axis=0)[::-1]
        idx = sorted(
            [i for i, r in enumerate(rows) if r.x * side > 0],
            key=lambda i: rows[i].x * side,
            reverse=True,
        )
        if not idx:
            continue
        cumul = delta[idx].cumsum(axis=0)
        for j, i in enumerate(idx):
            if j + 1 < len(idx) and rows[i].x == rows[idx[j + 1]].x:
                continue
            v = int(cumul[j].argmax())
            key = (int(cumul[j, v]), -int(shifts[v]), int(rows[i].x * side), side)
            if result is None or key > result:
                result = key
    best, negative, threshold, side = result if result is not None else (0, 0, 1, 1)
    step = -negative * side

    def rule(x):
        return step if x * side >= threshold else 0

    p = list(range(len(rows)))
    if change:
        for g in gs:
            donors = sorted(g, key=lambda i: side * rows[i].x, reverse=True)
            dest = sorted(g, key=lambda i: abs(rows[i].r) - rows[i].loss(step), reverse=True)
            for i, j in zip(dest, donors, strict=True):
                p[i] = j
    check_perm(rows, p)
    steps = [rule(rows[j].x) for j in p]
    assert value(rows, steps) == best
    return (
        rule,
        dict(
            gain_ms=best / den,
            numerator=best,
            denominator=den,
            side=side,
            threshold_us=threshold,
            shift_us=step,
            n_adjusted=sum(t != 0 for t in steps),
        ),
        steps,
    )


def decomposition(rows):
    """Evaluate the SAME fitted map on original, assigned, and uniformly
    permuted inputs. The map is fitted to the rank-aligned sets using outcomes.
    The uniform reference is descriptive, not an exchangeability assumption.
    """
    p = match(rows)
    check_perm(rows, p)
    trained = fit(transform(rows, p)).steps
    curve = {}
    for j, z in zip(p, trained, strict=True):
        assert curve.setdefault(rows[j].x, z) == z
    original = [curve[r.x] for r in rows]
    reference = defaultdict(list)
    actual = defaultdict(list)
    paired = defaultdict(list)
    for g in groups(rows):
        for i in g:
            r = rows[i]
            original_loss = abs(r.r)
            reference[r.day].append(original_loss - mean(Q(r.loss(original[j])) for j in g))
            actual[r.day].append(original_loss - r.loss(original[i]))
            paired[r.day].append(original_loss - r.loss(trained[i]))
    per = {}
    for day in sorted(actual):
        ref, real, combined = [
            mean(map(Q, all_days[day])) / 1000 for all_days in (reference, actual, paired)
        ]
        per[day] = dict(
            uniform_ms=float(ref),
            fixed_ms=float(real),
            combined_ms=float(combined),
            reassign_delta_ms=float(combined - real),
            order_vs_uniform_ms=float(real - ref),
        )
    avg = {k: mean(d[k] for d in per.values()) for k in next(iter(per.values()))}
    assert abs(avg["combined_ms"] - value(rows, trained) / scale(rows)[1]) < 1e-12
    return dict(
        dates=per,
        means=avg,
        changed_output=sum(a != b for a, b in zip(original, trained, strict=True)),
    )
