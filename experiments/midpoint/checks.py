"""Small constructed checks, with no field recordings or training data."""

from collections import Counter
from math import isclose

import numpy as np
from analysis import predictions
from predict import evaluate
from reach import ceiling, conservative, lower_phase, refined
from signals import RATE, Mark, Recording, paths


def record(marks, end=4.0):
    return Recording("artificial", "one", "one", "array", end, sorted(marks, key=lambda m: m.time), Counter())


def clocks(wobble):
    """Independent fixed schedules can appear responsive."""
    marks = []
    for n in range(5):
        s = (-1) ** n
        marks.append(Mark((600 * n + wobble * s + 100) / 1000, 0, 0, n))
        if n < 4:
            marks.append(Mark((600 * n + 300 - 5 * s + 100) / 1000, 100, 100, n + 10))
    _, cases, counts = next(evaluate(record(marks)))
    cases = [c for c in cases if c.b.end.locator == 3]
    if wobble == 10:
        assert counts["fixed_lag_pairs"] == 2 and not cases
    else:
        assert len(cases) == 1
    # Compute errors even on the deliberately rejected example.
    b, a = marks[6].time, marks[7].time
    p = 0.6 - 2 * wobble / 1000
    gap = marks[8].time - b
    f = [
        p,
        p + 0.1 * (a - b - p / 2),
        p + 0.1 * (marks[5].time + 0.6 - b - p / 2),
        marks[4].time - marks[2].time,
    ]
    errors = [round(abs(gap - v) * 1000, 6) for v in f]
    if cases:
        q = predictions(cases[0])
        assert np.allclose(f, [q[k] for k in ("median", "adjusted", "anticipated", "lag2")])
    print(f"±{wobble} ms, {len(cases)} admitted, errors", errors)
    return errors


def imposed(a):
    """Two directions in six-channel pressure with a known shift in the return."""
    rng = np.random.default_rng(105)
    x = np.zeros((6, 4 * RATE))
    pos = np.array([-42.0, -41.0, -40.0, 0.0, 1.0, 2.0])
    for slope, anchor in ((-10, 2.4), (12, 2.4 + a)):
        schedule = anchor - np.arange(4) * (0.6 if slope < 0 else 0.644)
        if slope < 0:
            schedule = np.r_[schedule, anchor + 0.6 + 0.1 * (a - 0.3)]
        for t in schedule:
            pulse = rng.normal(0, 300, 13)
            for ch, d in enumerate(pos.astype(int)):
                j = round(t * RATE) + slope * d
                x[ch, j - 6 : j + 7] = pulse
    marks, counts = paths(x, pos)
    assert counts["blind"] == 9
    rec = record(marks)
    (c,) = [c for c in next(evaluate(rec))[1] if c.b.end.time == 2.4]
    assert c.status == "scored" and isclose(c.outcome, c.b.period + c.correction, abs_tol=1e-10)
    # Truncation, earlier marks, an ambiguous return and missing coverage.
    assert paths(x[:, : int(c.issue * RATE)], pos)[0] == [m for m in marks if m.time < c.issue]
    for gap, slope, support, label in (
        (0.44, -160, -160, "before_cut"),
        (0.49, -160, -160, "in_buffer"),
        (0.53, -143, -143, "rival"),
        (0.55, -160, None, "local_only"),
    ):
        rival = Mark(2.4 + gap, slope, support, 555)
        assert next(evaluate(record(marks + [rival])))[1][0].status == label
    for end, label in ((3.0, "edge"), (4.0, "missing")):
        assert next(evaluate(record(marks[:-1], end)))[1][0].status == label


def propagation():
    # Stationary direct paths and arbitrary waiting. B is at the origin.
    rng = np.random.default_rng(79)
    a, p, q = rng.normal(size=(3, 50000, 3))

    def norm(u):
        return np.linalg.norm(u, axis=1)

    flight = norm(a) + rng.exponential(0.2, len(p))
    x, y = (flight + norm(r) - norm(r - a) for r in (p, q))
    limit = norm(p - q) ** 2 / (2 * (np.sqrt(y) - np.sqrt(x)) ** 2)
    assert np.all(limit + 1e-10 >= np.where(x <= y, norm(p), norm(q)))
    assert isclose(ceiling(0.0, 0.01, 28.0), 28.0) and np.isinf(ceiling(0.1, 0.1, 42))
    # Keep both inter-phone differences. Exercise the analytical refinement.
    lo = np.where((x <= y)[:, None], p, q)
    for u, v, b, d, r, s in zip(
        np.minimum(x, y),
        np.maximum(x, y),
        norm(lo),
        norm(p - q),
        abs(norm(q - a) - norm(p - a)),
        abs(norm(p) - norm(q)),
    ):
        assert refined(u, v, d, r, s) >= b - 1e-10
    # Perturb picks on two pairs and test the weaker motion-adjusted ceiling.
    pos = np.array([-42.0, -41.0, -40.0, 0.0, 1.0, 2.0])
    for low, h, e in ((0.052320, 0.054080, 0.00025), (0.061106, 0.066014, 0.001), (0.050434, 0.063246, 0.003)):
        assert np.isinf(conservative({3: low, 5: low, 0: h, 2: h}, pos, e))
    d = np.array([1.0, 0.0, 0.0])
    finite = 0
    for u, v, t in zip(a[:2000] * 500, p[:2000] * 500, flight[:2000] * 500):
        cue, target = {}, {}
        for j in (0, 2, 3, 5):
            z = v + pos[j] * d
            end = (t + np.linalg.norm(z)) / 1500
            lag = end - np.linalg.norm(z - u) / 1500
            start = end - lag * (1 + rng.uniform(-0.006, 0.006))
            cue[j] = round(start * 500000) + rng.integers(-124, 125)
            target[j] = round(end * 500000) + rng.integers(-124, 125)
        lags = {j: (target[j] - cue[j]) / 500000 for j in cue}
        if min(lags.values()) < 0:
            continue
        cap = conservative(lags, pos, 0.00025, (cue, target))
        assert cap >= np.linalg.norm(v)
        finite += np.isfinite(cap)
    assert finite > 0
    print("50,000 static and 2,000 perturbed geometries passed,", finite, "finite perturbed caps")


def ray(source, sensor, velocity, c):
    # Time to hit moving sensor from its position at emission.
    diff = sensor - source
    a = c * c - np.sum(velocity * velocity, axis=1)
    b = np.sum(diff * velocity, axis=1)
    q = np.sum(diff * diff, axis=1)
    return (b + np.sqrt(b * b + a * q)) / a


def opposing():
    """Intersect expanding wavefronts with moving points and optional surface images."""
    u, v, c0, seed = 10.0, 15.0, 1400.0, 602
    rng = np.random.default_rng(seed)
    N = 100000

    def object_velocity(speed):
        phase = rng.uniform(-np.pi, np.pi, N)
        return np.stack([speed * np.cos(phase), speed * np.sin(phase), np.zeros(N)], axis=-1)

    def point(depth):
        pts = rng.uniform(-1500, 1500, (N, 3))
        pts[:, 2] = -rng.uniform(0.01, depth, N)
        return pts

    x = point(2200)
    y = point(2200)
    V = object_velocity(v)
    delta = rng.uniform(-1, 1, N)
    c = rng.uniform(c0, 1600, N)
    d = np.linalg.norm(x - y, axis=1)
    e = 0.003
    delay = ray(x, y - V * delta[:, None], V, c) - delta
    m_neg = np.full(N, -np.inf)
    m_pos = m_neg.copy()
    for _ in range(3):
        p = point(25)
        U = object_velocity(u)
        pa = p.copy()
        pt = p.copy()
        pa[:, 2] *= rng.choice([-1, 1], N)
        pt[:, 2] *= rng.choice([-1, 1], N)
        tA = ray(x, pa, U, c)
        tT = delta + ray(y, pt + U * delta[:, None], U, c)
        observed = tT - tA + rng.choice([-2 * e, 2 * e], N)
        neg = (-observed - 2 * e) * (c0 - u) - 50
        pos = (observed - 2 * e) * (c0 - u) - 50
        m_neg = np.maximum(m_neg, neg)
        m_pos = np.maximum(m_pos, pos)
    assert np.all((m_neg <= 0) | (d - c * delta >= m_neg))
    assert np.all((m_pos <= 0) | (d + c * delta >= m_pos))
    assert np.all((m_neg <= 0) | (delay >= m_neg / (c0 + v)))
    signs = (m_neg > 0) & (m_pos > 0)
    assert signs.sum() > 1000
    assert np.all(2 * d[signs] >= m_neg[signs] + m_pos[signs])
    print("synthetic cases, opposite-order exclusions:", N, int(signs.sum()))


def envelope():
    """Compare exact sweeping and greedy corruption with direct enumeration."""
    from fractions import Fraction
    from itertools import pairwise, product
    from random import Random

    from bounds import Trial, fragility, pieces, retime, worst

    rng = Random(412)
    for _ in range(125):
        days = {
            day: [
                Trial(rng.choice([None, 0, 1, -2, 4]), rng.randint(-3, 3), rng.randint(-3, 3)) for _ in range(n)
            ]
            for day, n in enumerate([1, 2, 4])
        }
        days[1][0] = Trial(0, 0, 0)

        def mean(values):
            return sum(values, Fraction()) / len(values)

        ends = {0, 1}
        for block in days.values():
            for e, later, d in block:
                if d:
                    ends.add(max(0, Fraction(later if e is None else e, d)))

        def at(t, days=days):
            return (
                mean(
                    [
                        mean(
                            [
                                abs(t * d - later) if e is None else abs(e - later) - abs(e - t * d)
                                for e, later, d in block
                            ]
                        )
                        for block in days.values()
                    ]
                )
                / 20
            )

        expected = max(map(at, ends)) if at(max(ends) + 1) <= at(max(ends)) else float("inf")
        assert worst(pieces(days), 1) == expected
        n = 7
        for flags in product([False, True], repeat=n):
            if sum(flags) >= n:
                continue
            use = iter(flags)
            gain = mean(
                [
                    mean(
                        [
                            abs(d - later) if next(use) or e is None else abs(e - later) - abs(e - d)
                            for e, later, d in block
                        ]
                    )
                    for block in days.values()
                ]
            )
            if gain >= 0:
                n = min(n, sum(flags))
        assert fragility(days, 1) == (at(1), n)

        # One unit = 1 ms. All kinks are integers, so interpolate adjacent radii.
        def endpoint(row, radius, choose):
            e, c, f = row
            if e is None:
                return abs(c - f)
            return choose(abs(t - c) - abs(t - f) for t in range(e - radius, e + radius + 1))

        grid = []
        for radius in range(8):
            grid.append(
                [mean([mean([endpoint(r, radius, op) for r in g]) for g in days.values()]) for op in (min, max)]
            )
        start = grid[0][0]
        expected_hits = []
        for goal in (0, Fraction(1, 2)):
            side = int(goal > start)
            hit = 0 if goal == start else None
            for j, (a, b) in enumerate(pairwise(grid)):
                if hit is None and (goal - a[side]) * (goal - b[side]) <= 0:
                    hit = j + (goal - a[side]) / (b[side] - a[side])
            expected_hits.append(hit)
        result = retime(days, Fraction(1, 20), lambda r: r.last, lambda r: r.d)
        assert result == (start, *grid[3], *expected_hits)
    print("125 exact envelopes and minimum target counts reproduced by enumeration.")


def assignments():
    import assign

    tracks = [(np.array([0.0]), 0, {}), (np.array([1.0]), 0, {})]
    assert assign.solve(tracks, np.array([1.0]), 3, 0.25, 1) is None
    peaks = np.array([0.0, 1.0, 2.0])
    q = assign.solve(tracks, peaks, 3, 0.25, 0)[3]
    assert isclose(q[1] - q[0], 2.5)
    # Force A onto a later peak. No positive gap is possible.
    limits = {0.0: (2.0, 2.0), 1.0: (0.0, 1.0)}
    assert assign.solve(tracks, peaks, 3, 0.25, 1, limits) is None
    q = assign.solve(tracks, peaks, 3, 0.25, 0, limits)[3]
    assert isclose(q[1] - q[0], -0.5)
    print("Assignment uniqueness, gating and latest possible time passed.")


def check():
    import flexible

    flexible.verify()
    envelope()
    assignments()
    opposing()
    assert clocks(10) == [40, 37.5, 38.5, 0]
    assert clocks(15) == [60, 56.5, 57.5, 0]
    imposed(0.18)
    imposed(0.42)
    print("Both imposed corrections recovered. Prefix and blocking checks passed.")
    propagation()
    # Extremal subsonic motions and adverse opposing errors on adjacent ticks.
    rng = np.random.default_rng(790)
    for e in (0.00025, 0.001, 0.003):
        p = rng.uniform(0.35, 1.2, (10000, 3))
        gaps = p * (1400 - 15) / (1400 + 10) - 2 * e
        heard = rng.uniform(0.01, 1.8, len(gaps))
        obs = heard * (1400 + 15) / (1400 - 10) + 2 * e
        phases = [lower_phase(t, g, e) for t, g in zip(obs, np.median(gaps, axis=1))]
        assert np.allclose(phases, heard / np.median(p, axis=1))
    print("Listener bound at the extreme of each error budget passed.")
