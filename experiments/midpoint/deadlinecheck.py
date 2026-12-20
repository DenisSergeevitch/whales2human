"""Synthetic-only audit of the emission-clock deadline. Time in s, length in m."""

import deadline as implementation
import numpy as np
import prior

C0, C1, E, R, U, V = 1440.0, 1510.0, 0.003, 5.0, 10.0, 15.0
K = C0 * (U + V) / (C0 - V)
ratio = (C1 + K) / C1


def lower(D, delay):
    # Independent minimization over endpoint signs for both c and h.
    return 0.5 * min(
        D - 2 * R - 2 * U * E - c * t - U * abs(t) for c in [C0, C1] for t in (delay - 2 * E, delay + 2 * E)
    )


def lowerV(D, delay):
    return 0.5 * np.minimum.reduce(
        [D - 2 * R - 2 * U * E - c * t - U * abs(t) for c in [C0, C1] for t in (delay - 2 * E, delay + 2 * E)]
    )


def deadline(issue, t, li, H):
    return issue + (li - H / 2 - V * H / (C0 - V) - K * (issue - t + 2 * E) - C1 * E) / (C1 + K)


def extreme():
    # Source on a line between two receivers. Place origin at primary
    # reception of i. Primary moves toward the source; source and Q move
    # toward the primary at speed caps. Excess only on i to primary.
    c = C1
    H = 50.0
    si = 200.0
    sq = 450.0
    d = 1.15
    ei = -(si + H) / c
    qi = ei + sq / c

    def P(t):
        return U * t

    def Q(t):
        return si + sq + U * (qi - t)

    def B(t):
        return si - V * (t - ei)

    assert ei + (abs(B(ei) - P(0)) + H) / c == 0
    assert abs(ei + abs(B(ei) - Q(qi)) / c - qi) < 1e-12
    t0 = E
    q = qi - E
    D = abs(P(t0) - Q(t0)) + 2 * R
    L = lower(D, q - t0)
    G = ((c + U) * d + H) / (c - V)
    e5 = ei + G
    assert abs(d - (e5 + abs(B(e5) - P(d)) / c)) < 1e-12
    t5 = d - E
    issue = e5
    dt = deadline(issue, t0, L, H) - t5
    print("exactly at issue, residual D−t5 [ms]", dt * 1000)
    assert dt <= 0
    for name, term in [
        ("vH/(c0-v)", V * H / (C0 - V)),
        ("H/2", H / 2),
        ("K·2eps", K * 2 * E),
        ("c1·eps", C1 * E),
    ]:
        wrong = dt + term / (C1 + K)
        assert wrong > 0
        print("omitting", name, "wrong exclusion margin [ms]", wrong * 1e3)
    # Keep same scene, choose issue 80 ms later. Scored arrival follows I.
    issue = e5 + 0.080
    short = deadline(issue, t0, L, H) - t5
    assert t5 > issue and short > 0 and ratio * short <= issue - e5
    print("lead [ms] guaranteed and true", 1000 * ratio * short, 1000 * (issue - e5))


def nrm(x):
    return np.sqrt(np.sum(x * x, axis=-1))


def scenes(H, N=100000):
    rng = np.random.default_rng(58 + int(H))

    def vector(speed):
        unit = rng.normal(size=(N, 3))
        return unit / nrm(unit)[:, None] * np.broadcast_to(speed, (N,))[:, None]

    speed = rng.choice([C0, 1470, C1], (N, 1))
    b0 = vector(rng.uniform(40, 1900, N))
    bv = vector(V)
    p0 = np.zeros((N, 3))
    pv = vector(U)
    q0 = vector(rng.uniform(130, 1400, N))
    qv = vector(U)
    period = rng.uniform(0.35, 1.2, N)
    emits = np.column_stack(
        [np.arange(4)[None, :] * period[:, None], (3 + rng.uniform(0.86, 1.45, N)) * period]
    )

    def loc(x, v, t):
        return x[:, None] + v[:, None] * t[..., None]

    def recorded(x, v, t):
        excess = rng.choice([0, H], t.shape)
        # Solve moving receiver travel by fixed-point iteration, independently
        # of all inequality rearrangements. The contraction factor is <0.007.
        offset = loc(x, v, t) - loc(b0, bv, t)
        arrival = t.copy()
        for _ in range(9):
            true_range = nrm(offset + v[:, None] * (arrival - t)[..., None])
            arrival = t + (true_range + excess) / speed
        check = nrm(loc(x, v, arrival) - loc(b0, bv, t))
        assert abs((arrival - t) * speed - check - excess).max() < 1e-8
        return arrival + rng.choice([-E, E], t.shape), true_range, excess

    measured, actual, detour = recorded(p0, pv, emits)
    pre = measured[:, :3]
    other = recorded(q0, qv, emits[:, :3])[0]
    coarse = np.floor(pre)
    separation = loc(p0, pv, coarse) - loc(q0, qv, coarse)
    pe = rng.normal(size=separation.shape)
    pe *= 2 * R / nrm(pe)[..., None]
    D = 10 * np.floor(nrm(separation + pe) / 10) - 2 * U * (pre - coarse)
    li = lowerV(D, other - pre)
    assert np.min(actual[:, :3] + detour[:, :3] / 2 - li) > -1e-8
    issue = measured[:, 3] + 0.75 * np.median(np.diff(measured[:, :4], axis=1), axis=1) + 0.050
    t5 = measured[:, 4]
    fixed = deadline(issue[:, None], pre, li, H).max(axis=1)
    via_b4 = prior.transport(li, measured[:, 3:4] - pre, H)
    check = issue + implementation.deadline(via_b4.max(axis=1), issue - measured[:, 3])
    assert np.max(abs(check - fixed)) < 1e-10
    lead = (fixed - t5) * ratio
    truth = issue - emits[:, 4]
    assert np.min(truth - lead) > -1e-8
    assert np.all(t5[truth <= 0] >= fixed[truth <= 0] - 1e-8)
    assert np.all(truth[lead > 0] > 0)
    print(
        "H",
        H,
        "scenes",
        N,
        "at or after issue",
        int(sum(truth <= 0)),
        "excluded",
        int(sum(lead > 0)),
        "min lead slack ms",
        np.min(truth - lead) * 1000,
    )


if __name__ == "__main__":
    print("K, ratio", K, ratio)
    extreme()
    scenes(0)
    scenes(50)
