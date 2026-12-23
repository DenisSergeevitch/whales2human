"""Falsification checks using small exact problems. No input table required."""

import sys
from dataclasses import replace
from fractions import Fraction as Q
from itertools import combinations, combinations_with_replacement, permutations, product
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
from curves import clip, excess, monotone
from forecast import MODES, issue, train_fn
from levels import certificate, layers, screening
from samples import GOAL, Row, Slot, gain, groups, weights
from transport import (
    best_fixed,
    budget,
    cost_counts,
    family,
)

rng = Random(932804)


def fake(i, x, y, m=7, low=None, high=None, day="a", block=0, early=0):
    if low is None:
        low = rng.randrange(16 - m)
    if high is None:
        high = rng.randrange(1 + m)
    t = i * 5 + 20
    slot = Slot(day, (str(block), "A", "B"), i, (), 0, 0, t, t - early, True)
    return Row(slot, Q(low + high, 15), y, x + 10, x, m, high, 0)


def permutations_by_group(rows, lead, clock):
    sets = [
        [
            list(zip(g, p, strict=True))
            for p in permutations(g)
            if lead is None
            or all(
                getattr(rows[j].q, clock) <= rows[i].q.now + lead for i, j in zip(g, p, strict=True)
            )
        ]
        for g in groups(rows)
    ]
    for parts in product(*sets):
        p = list(range(len(rows)))
        for a in parts:
            for i, j in a:
                p[i] = j
        yield p


def reference_fit(rows, bits):
    # Three values determine each separate loss quadratic.
    at = {}
    for r, z, w in zip(rows, bits, weights(rows), strict=True):
        k = r.n(z)
        s = r.hits1 if z else r.p * 15 - r.hits1
        key = (z, k)
        at.setdefault(key, [Q(0)] * 3)
        for j in range(3):
            new = (1 - Q(j, 2)) * r.p + Q(j, 2) * (Q(s, k) if k else r.p)
            at[key][j] += w * (new - r.y) ** 2
    total = Q(0)
    for l, m, h in at.values():
        b = 2 * (l + h - 2 * m)
        assert b >= 0
        if b:
            a = l - h + b
            w = min(Q(1), max(Q(0), a / (2 * b)))
            total += w * (a - b * w)
        else:
            assert l == h == m
    return total


def swaps(p):
    todo = set(range(len(p)))
    result = len(p)
    while todo:
        result -= 1
        j = min(todo)
        while j in todo:
            todo.remove(j)
            j = p[j]
    return result


def binary():
    trials = 0
    for k in range(18):
        n = 3 + k % 3
        rows = [
            fake(
                i,
                rng.choice([-1, 0, 1]),
                rng.randrange(2),
                6 if i == 1 else 7,
                early=rng.randrange(14),
            )
            for i in range(n)
        ]
        rows.extend(
            fake(j, rng.choice([-1, 1]), rng.randrange(2), day="d", early=j) for j in range(2)
        )
        for clock in ("now", "raw"):
            for h in (0, 4, 6, 10, None):
                fixed = {}
                free = {}
                for p in permutations_by_group(rows, h, clock):
                    flag = tuple(rows[j].z for j in p)
                    if flag in fixed:
                        continue
                    fixed[flag] = gain(rows, [r.adjust(z) for r, z in zip(rows, flag, strict=True)])
                    free[flag] = reference_fit(rows, flag)
                got, bits = best_fixed(rows, h, clock)
                assert got == max(fixed.values()) == fixed[tuple(bits)]
                best, s, _, _ = family(rows, h, clock)
                assert best == max(free.values()) == free[s]
                trials += 1
        known = {}
        for p in permutations_by_group(rows, None, "now"):
            flags = tuple(rows[i].z for i in p)
            costs = swaps(p), sum(i < j for i, j in enumerate(p))
            prev = known.get(flags, (1000, 1000))
            known[flags] = tuple(min(a, b) for a, b in zip(costs, prev, strict=True))
        for s, t in known.items():
            assert cost_counts(rows, s) == t
        for j, name in enumerate(("swaps", "future")):
            opt = budget(rows, name)
            acceptable = [known[s][j] for s in fixed if fixed[s] >= GOAL]
            if not acceptable:
                assert opt is None
            else:
                assert opt[0] == min(acceptable)
                assert opt[2] == max(fixed[s] for s in known if known[s][j] <= opt[0])
                if opt[0]:
                    assert opt[1] == max(fixed[s] for s in known if known[s][j] < opt[0])
    return trials


def open_intervals():
    rows = [
        fake(i, 1 - i % 2 * 2, 0, 7, a, b, block=i // 2)
        for i, (a, b) in enumerate(((0, 3), (6, 6), (4, 2), (4, 0)))
    ]
    assert family(rows)[0] == Q(4, 1845)
    assert Q(1, 765) < family(rows)[0]
    # A unique exceptional n1 changes its own weights and cannot be folded into the 7/8 column.
    mixed = [fake(0, -1, 1, 7, 4, 0), fake(1, 1, 1, 6, 3, 0)]
    assert family(mixed)[0] == max(reference_fit(mixed, b) for b in ((0, 1), (1, 0)))
    return 2


def curve_truth(rows, signals, anchor, direction):
    # On each constant plateau the best shift is a clipping endpoint or the
    # weighted mean of y-p over a nonempty subset of unsaturated targets.
    w = weights(rows)
    knots = {Q(0)}
    for r in rows:
        knots.update((-r.p, 1 - r.p))
    for k in range(1, len(rows) + 1):
        for idx in combinations(range(len(rows)), k):
            knots.add(sum(w[i] * rows[i].e for i in idx) / sum(w[i] for i in idx))
    order = sorted({v * direction for v in signals})
    scores = [
        [a * (r.e**2 - (r.y - clip(r.p + t)) ** 2) for t in sorted(knots)]
        for r, a in zip(rows, w, strict=True)
    ]
    use = [order.index(u * direction) for u in signals]
    top = Q(0)
    zero = sorted(knots).index(0)
    for z in combinations_with_replacement(range(len(knots)), len(order)):
        if anchor and any(
            (x >= 0 and t < zero) or (x <= 0 and t > zero) for x, t in zip(order, z, strict=True)
        ):
            continue
        top = max(top, sum(scores[i][z[j]] for i, j in enumerate(use)))
    return top


def nonlinear():
    cases = 0
    for n in (2, 3, 4):
        for k in range(6):
            rows = [
                fake(
                    i,
                    rng.choice([-2, -1, 0, 1, 2]),
                    rng.randrange(2),
                    early=rng.randrange(7),
                    day="second" if i == n - 1 and k % 2 else "first",
                )
                for i in range(n)
            ]
            for sign, anchor in product((1, -1), (True, False)):
                opt = {}
                for h in (0, 6, None):
                    values = set()
                    for p in permutations_by_group(rows, h, "now"):
                        s = tuple(rows[i].x for i in p)
                        if s not in opt:
                            opt[s] = curve_truth(rows, s, anchor, sign)
                        values.add(opt[s])
                    lo, hi, _, _ = certificate(rows, excess, h, "now", sign, anchor)
                    assert lo <= max(values) <= hi
                    if h == 0:
                        assert lo == hi == max(values)
                        if sign == 1 and anchor:
                            assert lo == monotone(rows)[1]
                    cases += 1
    return cases


def broken_layers():
    # A single constant cut on each clipping interval can miss an interior optimum.
    tied = [fake(i, 1, i, 7, 3, 2) for i in range(2)]
    assert monotone(tied)[1] == Q(1, 36)
    assert certificate(tied, lead=0)[0] == Q(1, 36)
    # A different pairing at every height can strictly overstate attainability.
    tiny = [fake(0, 0, 1, 7, 0, 0), fake(1, 1, 0, 7, 0, 0), fake(2, 1, 0, 7, 5, 5)]
    truth = max(curve_truth(tiny, s, True, 1) for s in permutations([0, 1, 1]))
    assert truth == Q(1, 6)
    assert screening(layers(tiny), True) == Q(8, 27) > truth
    return 2


def reject_bad_scale():
    from curves import relative

    row = fake(0, 2, 1)
    assert relative(row) == Q(1, 5)
    try:
        relative(replace(row, a=row.x))
    except ValueError:
        return 2
    raise AssertionError("A zero MAD must be rejected")


def hide_answers():
    train = [fake(i, rng.choice([-1, 1]), i % 2, day=str(i % 3)) for i in range(28)]
    test = [fake(i, i - 4, i % 2, day="test") for i in range(8)]
    for mode in MODES:
        model = train_fn(train, mode)
        before = issue(test, model)[0]
        masked = [replace(r, y=1 - r.y, q=replace(r.q, gb=600000, clear=False)) for r in test]
        assert before == issue(masked, model)[0]
    return len(MODES)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Keep assertions enabled")
    for check in [binary, open_intervals, broken_layers, nonlinear, reject_bad_scale, hide_answers]:
        print(check.__name__, check(), flush=True)
    print("PASS")
