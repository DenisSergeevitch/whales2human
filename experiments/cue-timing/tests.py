"""Small exact controls, independent of the source datasets."""

import sys
from dataclasses import replace
from fractions import Fraction as Q
from itertools import combinations_with_replacement, permutations, product
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np

from bounded import bounded
from budget import Budget, best_forward, future_marginals, swap_marginals
from curves import (
    HI,
    LO,
    Case,
    check_perm,
    fit,
    groups,
    history,
    match,
    one_exchange,
    scale,
    transform,
)
from layers import layer
from lead import at_lead, decide, first
from noise import joint
from restriction import lock
from simple import best_step, decomposition
from study import predict, weight_gain

RNG = Random(346499)


def loss(r, z, clip=True, truth=None):
    y = r.y if truth is None else truth
    p = r.base + z
    return abs(y - (max(LO, min(HI, p)) if clip else p))


def synthetic(n, tied=False, edge=False):
    out = []
    cues = [RNG.randint(-2, 2) for _ in range(n)] if tied else RNG.sample(range(-3, 4), n)
    for i in range(n):
        endpoint = RNG.choice([LO, HI, 300000]) if edge else 300000
        d = -1 if endpoint == HI else 1
        b = endpoint + d * RNG.randrange(4)
        y = endpoint + d * RNG.randrange(4)
        out.append(
            Case(
                str(int(i == n - 1)),
                (),
                100 * i + 40,
                100 * i + RNG.randint(0, 39),
                cues[i],
                b,
                y,
                2,
            )
        )
    return out


def enumeration(rows, sign, anchor, clip):
    keys = sorted(set(sign * r.x for r in rows))
    pos = [keys.index(sign * r.x) for r in rows]
    weights = [1] * (len(rows) - 1) + [len(rows) - 1]
    assert list(scale(rows)[0]) == weights
    seq = []
    for z in combinations_with_replacement(range(-3, 4), len(keys)):
        if anchor and any(
            (x >= 0 and v < 0) or (x <= 0 and v > 0) for x, v in zip(keys, z, strict=True)
        ):
            continue
        seq.append([z[k] for k in pos])
    n = len(rows)
    truth = {}
    for a in permutations(range(n - 1)):
        p = a + (n - 1,)
        truth[p] = max(
            sum(
                w * (abs(r.r) - loss(r, z[j], clip))
                for r, j, w in zip(rows, p, weights, strict=True)
            )
            for z in seq
        )
        assert fit(transform(rows, p), sign, anchor, clip).numerator == truth[p]
    return truth


def nswaps(p):
    seen = set()
    cycles = 0
    for j in range(len(p)):
        if j not in seen:
            cycles += 1
            while j not in seen:
                seen.add(j)
                j = p[j]
    return len(p) - cycles


def small_limits():
    nchecked = 0
    for rep in range(16):
        tied = rep % 3 == 0
        rows = synthetic(5, tied, True)
        for sign, anchor, clip in product((1, -1), (False, True), (False, True)):
            truth = enumeration(rows, sign, anchor, clip)
            z = layer(rows, sign, anchor, clip)
            optimum = max(truth.values())
            assert z.witness <= optimum <= z.bound
            if not clip:
                assert z.bound == optimum == truth[tuple(match(rows, sign))]
            for h, clock in ((0, "now"), (100, "now"), (180, "raw"), (220, "raw")):
                restricted = {
                    p: a
                    for p, a in truth.items()
                    if all(getattr(rows[j], clock) <= rows[i].now + h for i, j in enumerate(p))
                }
                z = layer(rows, sign, anchor, clip, h, clock)
                assert tuple(z.perm) in restricted
                assert z.witness <= max(restricted.values()) <= z.bound
            for donor in (0, 1):
                z = layer(rows, sign, anchor, clip, 100, "now", fixed={0: donor})
                allowed = [
                    v
                    for p, v in truth.items()
                    if p[0] == donor and all(j <= i + 1 for i, j in enumerate(p))
                ]
                assert z.witness <= max(allowed) <= z.bound
            if not tied and clip:
                stats, _ = one_exchange(rows, anchor, sign)
                for a, i, j in stats:
                    p = list(range(len(rows)))
                    p[i], p[j] = j, i
                    assert a == truth[tuple(p)]
                if sign == 1:
                    for key in ("swaps", "future"):
                        ub = Budget(rows, 3, key).bounds(anchor)
                        for k in range(4):

                            def size(p, key=key):
                                if key == "swaps":
                                    return nswaps(p)
                                return sum(i < j for i, j in enumerate(p))

                            assert (
                                max(v for p, v in truth.items() if size(p) <= k) <= ub[k].numerator
                            )
            nchecked += len(truth)
        for cap in (1, 2):
            z = [RNG.randint(-3, 3) for _ in rows]
            g = groups(rows)[0]
            perm = best_forward(rows, g, z, cap)

            def cost(p, rows=rows, z=z):
                return sum(loss(rows[i], z[j]) for i, j in enumerate(p))

            assert sorted(perm) == g and sum(i < j for i, j in enumerate(perm)) <= cap
            assert cost(perm) == min(
                cost(p) for p in permutations(g) if sum(i < j for i, j in enumerate(p)) <= cap
            )
    return nchecked


def exhaustive_budget():
    # All slopes, all rankings, all local active counts, and all permutations
    # for n<=5. Detect errors in a prefix test independently of its proof.
    ntests = 0
    for n in range(2, 6):
        vec = np.array(list(product([-1, 0, 1], repeat=n)))
        ps = np.array(list(permutations(range(n))))
        k = n // 2
        future = (ps > np.arange(n)).sum(axis=1)
        swaps = np.array([nswaps(p) for p in ps])
        for ranks in ps:
            for fn, resource in ((future_marginals, future), (swap_marginals, swaps)):
                raw = fn(vec, ranks, k)
                for h in range(1, n):
                    active = ranks < h
                    actual = vec @ active[:, None] + np.cumsum(raw[:, h - 1], axis=1)
                    scores = vec @ (active[ps].astype(int)).T
                    for m in range(1, k + 1):
                        brute = scores[:, resource <= m].max(axis=1)
                        assert np.array_equal(actual[:, m - 1], brute)
                        ntests += len(vec)
    return ntests


def bounded_toys():
    checked = 0
    for _ in range(8):
        rows = synthetic(4, True, True)
        for d, mono in product((1, 2, 4), (True, False)):
            f = bounded(rows, d, mono)

            def total(fn, rows=rows):
                return sum((1 if i < 3 else 3) * loss(r, fn(r.x)) for i, r in enumerate(rows))

            vals = []
            for p in product((0, 1) if mono else (-1, 0, 1), repeat=4):
                a, b, c, e = p
                table = {-2: Q(-b - a, d), -1: Q(-b, d), 0: 0, 1: Q(c, d), 2: Q(c + e, d)}
                vals.append(total(table.get))
            assert total(f) == min(vals)
            checked += 1
    return checked


def brute_noise(rows, ex, ey, anchor):
    # Continuous cue selection: a strictly smaller output requires that
    # the lower endpoint can be placed strictly left of the other's upper.
    best = 0
    for z in product(range(-3 - ey, 4 + ey), repeat=len(rows)):
        boxes = [(r.x - ex, r.x + ex, s) for r, s in zip(rows, z, strict=True)]
        if anchor:
            boxes.append((0, 0, 0))
        if any(a >= d and s < t for a, b, s in boxes for c, d, t in boxes):
            continue
        total = 0
        for i, (r, v) in enumerate(zip(rows, z, strict=True)):
            total += (1 if i < 2 else 2) * max(
                abs(y - r.base) - loss(r, v, True, y)
                for y in range(max(LO, r.y - ey), min(HI, r.y + ey) + 1)
            )
        best = max(best, total)
    return best


def perturbations():
    n = 0
    for _ in range(12):
        rows = synthetic(3, True, True)
        for ex, ey, anchor in product((0, 1, 2), (0, 1, 2), (False, True)):
            ref = brute_noise(rows, ex, ey, anchor)
            assert ref == joint(rows, ex, ey, anchor)[0]
            n += 1
    return n


def step_controls():
    # All possible within-group permutations, all integer heights on
    # these small examples, ties, clipping, zero-only and repeated inputs.
    tests = 0
    for k in range(24):
        rows = synthetic(5, True, True)
        if k == 0:
            rows = [replace(r, x=0) for r in rows]
        for flexible in (False, True):
            best = None
            perms = [p + (4,) for p in permutations(range(4))] if flexible else [tuple(range(5))]
            for side in (-1, 1):
                for threshold in {side * r.x for r in rows if side * r.x > 0}:
                    for h in range(4):
                        for p in perms:
                            score = 0
                            for i, j in enumerate(p):
                                u = h * side if side * rows[j].x >= threshold else 0
                                score += (4 if i == 4 else 1) * (abs(rows[i].r) - loss(rows[i], u))
                            item = (score, -h, threshold, side)
                            best = item if best is None else max(best, item)
            if best is None:
                best = (0, 0, 1, 1)
            f, params, _ = best_step(rows, flexible)
            assert (
                params["numerator"],
                -abs(params["shift_us"]),
                params["threshold_us"],
                params["side"],
            ) == best
            assert f(0) == 0
            assert [f(i) for i in range(-5, 6)] == sorted(f(i) for i in range(-5, 6))
            tests += 1
        # Exact average for the frozen curve over all permutations.
        p = match(rows)
        f = fit(transform(rows, p))
        v = {rows[j].x: u for j, u in zip(p, f.steps, strict=True)}
        scores = [
            sum(
                (4 if i == 4 else 1) * (abs(rows[i].r) - loss(rows[i], v[rows[j].x]))
                for i, j in enumerate(a + (4,))
            )
            for a in permutations(range(4))
        ]
        assert (
            abs(sum(scores) / (len(scores) * 8000) - decomposition(rows)["means"]["uniform_ms"])
            < 1e-14
        )
        tests += 1
    return tests


def fixed_decomposition_limits():
    # Exhaustive enumeration of every assignment and deadline change for
    # small groups with nonchronological releases and repeated cues.
    count = 0
    for _ in range(8):
        v = synthetic(5, True, True)
        rows = [replace(r, raw=r.now - RNG.randint(0, 300)) for r in v]
        cutoffs = {0} | {s.raw - r.now for r in rows for s in rows if s.raw > r.now}
        for anchor in (False, True):
            ref = enumeration(rows, 1, anchor, True)
            for h in cutoffs:
                ok = {
                    p: w
                    for p, w in ref.items()
                    if all(rows[j].raw <= rows[i].now + h for i, j in enumerate(p))
                }
                z = layer(rows, 1, anchor, True, h, "raw")
                assert tuple(z.perm) in ok
                assert z.witness <= max(ok.values()) <= z.bound
                exact = max(ok.values())
                _, g, perm, _ = decide(rows, h, "raw", anchor, exact)
                assert tuple(perm) in ok and g == exact
                ub, _, perm, _ = decide(rows, h, "raw", anchor, exact + 1)
                assert perm is None and ub < exact + 1
                count += 1
    return count


def future_counterexample():
    """Three-slot control suggested by the independent OpenResearch audit.
    The witness found by a single relaxed path may fall below the attainable gain.
    The numbers are synthetic, in microseconds, not observed whale events.
    """
    rows = [
        Case("toy", (), t, t, x, HI - 1200 * b, HI - 1200 * y, LO)
        for t, x, b, y in zip((1, 3, 4), (1, 3, 2), (1, 1, 4), (0, 1, 0), strict=True)
    ]
    for anchor in (False, True):
        reachable = []
        for h in range(4):
            values = [
                fit(transform(rows, p), anchor=anchor).numerator
                for p in permutations(range(3))
                if all(rows[j].now <= rows[i].now + h for i, j in enumerate(p))
            ]
            reachable.append(max(values))
        assert reachable == [4800, 4800, 6000, 6000]
        lower, relaxed = at_lead(rows, 2, "now", anchor)
        assert lower == 4800 and relaxed.bound == 6000
        answer = first(rows, "now", anchor)
        assert answer["first_us"] == 2 and answer["witness"] == 6000
        assert answer["previous_upper"] == 4800
    return 2


def boundary_tests():
    one = Case("toy", (), 1, 1, 1, LO, LO + 2000, LO)
    for anchor in (True, False):
        assert first([one], "now", anchor)["first_us"] == 0
        assert first([replace(one, y=LO)], "now", anchor)["first_us"] is None
        a = replace(one, x=1, y=LO + 5000)
        b = replace(one, now=2, raw=1, x=2, y=LO)
        assert first([a, b], "raw", anchor)["first_us"] == 0
        assert first([a, b], "now", anchor)["first_us"] == 1
    for center in (0, 0.5, Q(1, 2)):
        data = [replace(one, x=center, y=LO + t) for t in (1, 2)]
        assert joint(data, 1, 0, True)[0] == 3
    return 11


def held_mutation():
    train = synthetic(5, True, True)
    test = [replace(r, day="new") for r in synthetic(5, True, True)]
    hidden = [replace(r, y=LO if r.y != LO else HI, clear=not r.clear) for r in test]
    for mode in ("rank", "step", "current", "history"):
        assert predict(train, test, mode) == predict(train, hidden, mode)
    return 4


def line_check():
    # Optimal absolute loss occurs at zero or at a ratio for some allowed assignment.
    for _ in range(12):
        data = synthetic(5, True, True)
        for change in (False, True):
            ps = [p + (4,) for p in permutations(range(4))] if change else [tuple(range(5))]
            best = 0
            for p in ps:
                rows = transform(data, p)
                candidates = {Q(0)} | {Q(r.r, r.x) for r in rows if r.x}
                for a in candidates:
                    v = sum(
                        (4 if i == 4 else 1) * (abs(r.r) - abs(r.r - a * r.x))
                        for i, r in enumerate(rows)
                    )
                    best = max(best, v)
            assert weight_gain(data, change) == float(Q(best) / 8000)
    return 24


def crossing_control():
    """Two synthetic rows from the OpenResearch interpretation audit.
    Crossing a threshold jointly does not even determine the sign of the
    interaction of the four optima. Times, cues and residuals in us.
    """
    for residuals, expected in (
        ((0, 6000), (0, 1500, 0, 3000, 1500)),
        ((1800, 2400), (1350, 1800, 1800, 2100, -150)),
    ):
        pair = [
            Case("toy", (), t, t, x, LO, LO + r, LO)
            for t, x, r in zip((0, 10000), (6000, 3000), residuals, strict=True)
        ]
        # Enumerate both orders and all breakpoints of w in [0,1].
        # No clipping here, since every prediction is at most LO + 6000.
        linear, curve = [], []
        for data in (pair, pair[::-1]):
            x0, x1 = data[0].x, data[1].x
            a, c = residuals
            weights = {Q(0), Q(1), *(Q(r, x) for r, x in ((a, x0), (c, x1)) if r <= x)}
            linear.append(max((a + c - abs(a - w * x0) - abs(c - w * x1)) / 2 for w in weights))
            curve.append(
                max(
                    Q(a + c - abs(a - u) - abs(c - v), 2)
                    for u, v in product({0, a, c}, repeat=2)
                    if (x0 - x1) * (u - v) >= 0
                )
            )
        wi, wp, fi, fp = linear[0], max(linear), curve[0], max(curve)
        assert (wi, wp, fi, fp, fp - fi - wp + wi) == expected
        assert max(wp, fi) < 2000 <= fp
        assert first(pair, "now", True)["first_us"] == 10000
        reversed_cues = transform(pair, [1, 0])
        assert first(reversed_cues, "now", True)["first_us"] == 0
        assert fit(transform(pair, match(pair))).numerator == fit(reversed_cues).numerator
    return 2


def incompatible_layers():
    # The independent per-level optimum can be too high even when all
    # high sets are nested. LO plays the role of zero in this example.
    cases = [
        Case("toy", (), t, t, x, LO, LO + y, LO)
        for t, (x, y) in enumerate(zip((0, 2, 1), (1, 2, 0), strict=True))
    ]
    for anchor in (True, False):
        exact = max(
            fit(transform(cases, p), anchor=anchor).numerator
            for p in permutations(range(3))
            if all(j <= i + 1 for i, j in enumerate(p))
        )
        upper = layer(cases, anchor=anchor, lead=1).bound
        assert exact == 2 and upper == 3
        # Fixing a slot leaves all three terms and their weights in the score.
        locked = lock(cases, {1})
        assert list(scale(locked)[0]) == list(scale(cases)[0]) and locked[1].y == cases[1].y
        assert all(p[1] == 1 for p in (match(locked), layer(locked, anchor=anchor).perm))
    return 2


def negative_controls():
    # Clipping can make a sorted assignment strictly worse for a fixed curve.
    r = Case("a", (), 1, 0, -2, 115000, 113000, 0)
    t = Case("a", (), 2, 1, -1, 16000, 15000, 0)
    assert loss(r, -50000) + loss(t, -1000) == 48000
    assert loss(r, -1000) + loss(t, -50000) == 1000
    assert loss(r, -50000, False) + loss(t, -1000, False) < loss(r, -1000, False) + loss(
        t, -50000, False
    )
    # A repeated past cue is feasible only with reuse.
    p = history([r, t])
    assert p == [0, 0]
    check_perm([r, t], p, True, 0)
    for perm, allow in ((p, False), ([1, 0], True)):
        try:
            check_perm([r, t], perm, allow, 0)
        except AssertionError:
            continue
        raise AssertionError("future or duplicate accepted")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Keep assertions enabled")
    negative_controls()
    for fn in (
        exhaustive_budget,
        small_limits,
        bounded_toys,
        perturbations,
        step_controls,
        fixed_decomposition_limits,
        future_counterexample,
        boundary_tests,
        held_mutation,
        line_check,
        crossing_control,
        incompatible_layers,
    ):
        print(fn.__name__, fn(), flush=True)
    print("PASS")
