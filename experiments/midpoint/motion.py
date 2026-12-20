"""Independent kinematic checks of B1--B3 propagation and two-sided matching gate."""

from math import isclose

import numpy as np
import prior

C0, C1 = 1440.0, 1510.0
E, U, V, R = 0.003, 10.0, 15.0, 5.0


def norm(v):
    return np.sqrt((v * v).sum(axis=-1))


def dot(v, w):
    return (v * w).sum(axis=-1)


def ray(src, rec, velocity, c, excess=0.0):
    # Solve c*t = |rec+velocity*t-src| + excess from an emission.
    offset = excess / c
    q = rec - src + velocity * offset[..., None]
    b = dot(q, velocity)
    a = c * c - dot(velocity, velocity)
    dt = offset + (b + np.sqrt(b * b + a * dot(q, q))) / a
    assert abs(c * dt - norm(rec + velocity * dt[..., None] - src) - excess).max() < 1e-7
    return dt


def Dlow(D, h):
    t = h + 2 * E
    return 0.5 * (D - 2 * R - 2 * U * E - U * abs(t) - np.maximum(C0 * t, C1 * t))


def bound(D, h, d, H):
    return Dlow(D, h) - H / 2 - (C0 * (U + V) * d + V * H) / (C0 - V)


def gate(D, H):
    return (D + 2 * R + 2 * U * E + H) / (C0 - U) + 2 * E


def random_cases(H, seed=4512, n=100000):
    rng = np.random.default_rng(seed)

    def vec(shape, r):
        v = rng.normal(size=(*shape, 3))
        return v / norm(v)[..., None] * r

    def corners(shape, r):
        return rng.choice([-r, r], shape)

    c = rng.choice([C0, C1, 1470.0], n)
    p = vec((n,), rng.uniform(100, 3500, (n, 1)))
    z = p + vec((n,), rng.uniform(120, 1400, (n, 1)))
    vp = vec((n,), U)
    vz = vec((n,), U)
    vb = vec((n,), V)
    # Three previous emissions, each interval 0.38--1.15 seconds.
    gaps = rng.uniform(0.38, 1.15, (n, 3))
    times = np.column_stack([-np.cumsum(gaps[:, ::-1], axis=1)[:, ::-1], np.zeros(n)])
    source = times[..., None] * vb[:, None]

    def body(P, W, t):
        return P[:, None] + W[:, None] * t[..., None]

    pa = body(p, vp, times)
    qa = body(z, vz, times)
    pd = rng.choice([0, H], size=(n, 4))
    qd = rng.choice([0, H], size=(n, 4))
    t = times + ray(source, pa, vp[:, None], c[:, None], pd)
    s = times + ray(source, qa, vz[:, None], c[:, None], qd)
    T = t + corners(t.shape, E)
    S = s + corners(s.shape, E)
    # Each primary tick rounded toward earlier full seconds; the station
    # positions there may individually be off by up to 5 m.
    j = np.floor(T)
    dp = body(p, vp, j) + vec(t.shape, R)
    dq = body(z, vz, j) + vec(t.shape, R)
    floor = 10 * np.floor(norm(dp - dq) / 10)
    lo = floor - 2 * U * (T - j)
    hi = floor + 10 + 2 * U * (T - j)
    true_ranges = norm(body(p, vp, t) - source)
    h = S - T
    gate_margin = gate(hi, H) - abs(h)
    assert gate_margin.min() >= 0
    assert np.min(true_ranges + pd / 2 - Dlow(lo, h)) >= -1e-7
    d_hi = T[:, 3:] - T[:, :3] + 2 * E
    propagated = bound(lo[:, :3], h[:, :3], d_hi, H)
    r4 = np.maximum(0, propagated.max(axis=1))
    assert np.min(true_ranges[:, 3] - r4) >= -1e-7
    # Choose an incident cue, giving its true primary arrival by
    # construction. Calculate the actual direct interception by moving B.
    x = rng.uniform(0.09, 0.9, n)
    arr = t[:, -1] + x
    a = arr + corners((n,), E) - T[:, -1]
    pulse_dir = vec((n,), 1.0)
    rr = rng.uniform(10, 5000, n)
    y = p + vp * arr[:, None] + rr[:, None] * pulse_dir
    emit = arr - (rr + rng.choice([0, H], n)) / c
    tau = emit + ray(y, vb * emit[:, None], vb, c)
    direct = -(p + vp * t[:, -1, None])
    angle = np.arccos(np.clip(dot(pulse_dir, direct) / norm(direct), -1, 1))
    inferred = np.minimum(np.pi, angle + np.pi / 6)
    w = 1 - np.cos(np.maximum(0, inferred - np.pi / 6))
    M = w * r4 - H
    lower = (C0 - U) / (C0 + V) * (a - 2 * E) + M / np.where(M >= 0, C1 + V, C0 + V)
    period = np.median(np.diff(T, axis=1), axis=1)
    upper = ((C0 + U) * (period + 2 * E) + H) / (C0 - V)
    truth = np.median(gaps, axis=1)
    assert (lower > 0).all()
    assert np.min(upper - truth) > -1e-8
    assert np.min(tau - lower) > -1e-8
    assert np.min(tau / truth - lower / upper) > -1e-8
    # Compare independently derived array results to the actual scalar implementation.
    for i in range(0, n, 100):
        for j in range(3):
            assert abs(h[i, j]) <= prior.gate(hi[i, j]) / prior.FS
            r = prior.lower_range(lo[i, j], h[i, j], R)
            g = prior.transport(r, T[i, 3] - T[i, j], H)
            assert isclose(propagated[i, j], g, abs_tol=1e-9)
        assert isclose(prior.phase_floor(r4[i], a[i], period[i], w[i], H), lower[i] / upper[i], abs_tol=1e-11)
    print(
        "Excess", H, "m,", n, "scenes passed, minimum phase slack", round(min(tau / truth - lower / upper), 6)
    )


def adverse():
    H = 50.0
    c = C0
    # The two opposite extremal gate configurations both use receiver
    # recession in the direction of the adverse reception time.
    M = 599.99999
    for side, age in ((1, 0.82), (-1, 0.0)):
        # Nominal distance M at the last whole second; actual M+2R.
        # Source outside both phones on the earlier-arrival side.
        d = M + 2 * R + 2 * U * (age + E)
        hh = (d + H) / (c - U)
        primary = age + side * E
        secondary = primary + side * hh
        P = -side * U * primary
        Q = M + 2 * R + side * U * secondary
        source = -1200 if side > 0 else 2000
        delta_p = 0 if side > 0 else H
        delta_q = H - delta_p
        assert abs(c * (secondary - primary) - (abs(Q - source) + delta_q - abs(P - source) - delta_p)) < 1e-8
        measured = secondary + side * E - age
        upper = 600 + 2 * U * age
        assert abs(measured) <= gate(upper, H)
        assert isclose(prior.ranges([(0, 59), (1, 100)], round(age * prior.FS))[1], upper)
        assert abs(measured) <= prior.gate(upper) / prior.FS
        short = 1000 * (abs(measured) - gate(upper, 0))
        assert 34.96 < short < 34.97
        print("Sign", side, "omitting excess misses by", round(short, 3), "ms")
    # True primary range s_i. The recipient and primary close at v+u,
    # and primary excess falls from 50 at i to 0 at 4. Put the primary
    # at 0 at i reception. Secondary is on the opposite side of B.
    si = 800.0
    sq = 220.0
    dt = 0.95
    h0 = (sq - si - H) / c
    G = ((c + U) * dt + H) / (c - V)
    s4 = si - V * G - U * dt
    assert abs(c * dt - (c * G + s4 - si - H)) < 1e-10
    hhat = h0 - 2 * E  # primary pick late, secondary early
    D = si + sq + U * abs(h0) + 2 * R
    pred = bound(D, hhat, dt, H)
    assert pred <= s4 and pred + V * H / (C0 - V) > s4
    got = prior.transport(prior.lower_range(D, hhat, R), dt - 2 * E, H)
    assert isclose(pred, got)
    print(
        "Adverse slack",
        round(s4 - pred, 4),
        "m, without motion during excess",
        round(s4 - (pred + V * H / (C0 - V)), 4),
        "m",
    )


if __name__ == "__main__":
    adverse()
    for H in (0.0, 50.0):
        random_cases(H)
