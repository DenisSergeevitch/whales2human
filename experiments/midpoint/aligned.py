"""Synthetic-only propagation and time-order checks. Length in m, time in s."""

import numpy as np
from localpair import floor_table

C0, C1, E, U, V = 1440.0, 1510.0, 0.003, 10.0, 15.0


def period(x):
    return np.median(np.diff(x, axis=1), axis=1)


def bounds(A, B, aq, bq, H):
    # Input: measured primary times [n,4] on each source train,
    # secondary earlier times [n,3] only. Return a 3x3 lower bound.
    la = ((C0 - U) * (A[:, 3:] - A[:, :3] - 2 * E) - H) / (C0 + V)
    ub = ((C0 + U) * (B[:, 3:] - B[:, :3] + 2 * E) + H) / (C0 - V)
    up = ((C0 + U) * (period(B) + 2 * E) + H) / (C0 - V)
    d = aq[:, :, None] - bq[:, None, :] - 2 * E
    c = np.where(d >= 0, C0, C1)
    q = (c * d - U * abs(d)) / (c + V)
    rhs = q + ((C0 - V) * la[:, :, None] - H) / (C0 + V) - ub[:, None, :]
    return np.maximum(0, rhs) / up[:, None, None], rhs, d, up


def norm(q):
    return np.sqrt((q * q).sum(axis=-1))


def dot(a, b):
    return (a * b).sum(axis=-1)


def propagation(x, vel, c, excess):
    # Intersect ray with moving endpoint forward or backward.
    # Solve |x+t*vel| + excess = c*t; use positive root and verify.
    a = c * c - dot(vel, vel)
    b = c * excess + dot(vel, x)
    y = dot(x, x) - excess**2
    t = (b + np.sqrt(b * b + a * y)) / a
    assert np.max(abs(c * t - excess - norm(x + vel * t[..., None]))) < 2e-9
    return t


def adverse():
    c = C0
    H = 50.0
    p = 0.9
    x = 0.4
    # One-dimensional motion embedded in 3D. Three nominal gaps per train in P.
    B = np.array([-2.75, -1.78, -0.9, 0.0])
    A = x + np.arange(-3, 1) * 0.35
    Btrue = B + np.array([-E, E, -E, E])
    Atrue = A + np.array([E, E, E, -E])

    def P(t):
        return -260.0 - U * np.abs(t - Btrue[-1])

    # Correct arrangement of primary excess and pick errors attains
    # the emitted median upper bound on gaps 1 and 3.
    dpB = np.array([0, 30, H, 0])
    dpA = np.array([0, 0, 0, H])
    b4 = Btrue[-1] + P(Btrue[-1]) / c
    up = ((c + U) * (p + 2 * E) + H) / (c - V)
    tau = 0.48 * up
    sep = ((c + V) * tau - (c - U) * (x - 2 * E) + H) / 2
    a4 = Atrue[-1] - (abs(P(Atrue[-1]) + sep) + H) / c

    # B moves towards P and A away, both at the speed bound.
    def source(times, Vx, last, origin):
        return origin + Vx * (times - last)

    def train(tp, excess, Vx, last, origin):
        em = (c * tp + P(tp) - origin + Vx * last - excess) / (c + Vx)
        sx = source(em, Vx, last, origin)
        assert np.all(sx > P(tp)) and np.min(np.diff(em)) > 0
        assert np.max(abs((tp - em) * c - excess - abs(sx - P(tp)))) < 1e-9
        return em, sx

    ea, sa = train(Atrue, dpA, V, a4, -sep)
    eb, sb = train(Btrue, dpB, -V, b4, 0.0)
    assert abs(a4 - ea[-1]) + abs(b4 - eb[-1]) < 1e-12
    assert abs(up - np.median(np.diff(eb))) < 1e-12
    assert abs(c * (b4 + tau - a4) - abs(-V * tau + sep)) < 1e-9

    # Q moves away. No A4 or B4 arrival is calculated there.
    def other(em, s, excess, err):
        t = (em[:3] * c + 100 - s[:3] + excess) / (c - U)
        assert np.min(100 + U * t - s[:3]) > 0
        assert max(abs((t - em[:3]) * c - abs(100 + U * t - s[:3]) - excess)) < 1e-9
        return t + err

    def required(t, em, s, delta):
        e = (c - U) * (t[:3] - t[2]) + c * (em[2] - em[:3]) + s[:3] - s[2] + delta
        assert np.min(e) >= -1e-10 and np.max(e) <= H + 1e-10
        assert np.all((e >= -1e-10) & (e <= H + 1e-10))
        print("Q excesses", e)
        return e

    aq = other(ea, sa, required(A, ea, sa, H), E)
    bq = other(eb, sb, required(B, eb, sb, 0.0), -E)
    limits, _, d, _ = bounds(A[None], B[None], aq[None], bq[None], H)
    print("true phase", tau / up, "bound best among nine", limits.max(), "bound i=j=3", limits[0, 2, 2])
    assert abs(limits.max() - 0.48) < 1e-11 and abs(limits[0, 2, 2] - 0.48) < 1e-11
    print("if H omitted only from earlier comparison", limits.max() + H / (c + V) / up)
    assert limits.max() + H / (c + V) / up > 0.5
    print("if U*d omitted only from prior comparison", limits[0, 2, 2] + U * abs(d[0, 2, 2]) / (c + V) / up)
    assert np.ptp(aq - A[:3]) < 1e-10 and np.ptp(bq - B[:3]) < 1e-10
    assert np.max(abs(np.diff(aq) - np.diff(A[:3]))) < 1e-12
    assert np.max(abs(np.diff(bq) - np.diff(B[:3]))) < 1e-12
    assert 0.48 + (c - V) * H / (c + V) ** 2 / up > 0.5 and 0.48 + H / (c - V) / up > 0.5
    print("elapsed companion gaps ms", np.diff(aq) * 1e3, np.diff(bq) * 1e3)
    print(
        "if H omitted separately in L_A,U_B,Umed",
        0.48 + (c - V) * H / (c + V) ** 2 / up,
        0.48 + H / (c - V) / up,
        tau / (up - H / (c - V)),
    )
    # Outside eligibility, if A4 were allowed to be emitted 100 ms before
    # B4 by a stationary source at 14.4 m, true arrival would precede
    # B4 by 90 ms. Clamping a signed lower bound to zero would fail.


def random(seed, n, H):
    rng = np.random.default_rng(seed)

    def vectors(radius):
        v = rng.normal(size=(n, 3))
        return (v / norm(v)[:, None]) * np.broadcast_to(radius, (n,))[:, None]

    def extremes(v):
        return rng.choice([-v, v], (n, 4))

    def trajectory(x, v, t):
        return x[:, None, :] + v[:, None, :] * t[..., None]

    def train():
        p = rng.uniform(0.36, 1.19, (n, 1))
        g = p * rng.uniform(0.955, 1.045, (n, 3))
        return np.column_stack((-np.cumsum(g[:, ::-1], axis=1)[:, ::-1], np.zeros(n)))

    A, B = train(), train()
    A += period(B)[:, None] * rng.uniform(0.25, 0.75, (n, 1))
    p0 = np.zeros((n, 3))
    vp = vectors(U)
    q0 = vectors(rng.uniform(100, 1600, n))
    vq = vectors(U)
    a0 = vectors(rng.uniform(150, 3800, n))
    va = vectors(V)
    b0 = vectors(rng.uniform(150, 3800, n))
    vb = vectors(V)
    c = rng.choice([C0, 1470.0, C1], size=n)

    def make(primary, origin, vel):
        tp = primary + extremes(E)
        delta = rng.choice([0.0, H], (n, 4))
        deltaQ = rng.choice([0.0, H], (n, 3))
        px = trajectory(p0, vp, tp)
        sx = trajectory(origin, vel, tp)
        em = tp - propagation(sx - px, -vel[:, None], c[:, None], delta)
        place = trajectory(origin, vel, em)
        e = em[:, :3]
        assert np.all(np.diff(em, axis=1) > 0)
        tq = e + propagation(trajectory(q0, vq, e) - place[:, :3], vq[:, None], c[:, None], deltaQ)
        assert np.all(np.diff(tq, axis=1) > 0)
        return em, tq + extremes(E)[:, :3], place

    ea, qa, xa = make(A, a0, va)
    eb, qb, _ = make(B, b0, vb)
    a4 = ea[:, -1]
    tau = a4 + propagation(b0 + vb * a4[:, None] - xa[:, 3], vb, c, 0.0) - eb[:, 3]
    actual = tau / period(eb)
    ratios, rhs, d, up = bounds(A, B, qa, qb, H)
    assert np.all(tau > 0)
    for i in range(0, n, 100):
        # Independently calculated array vs implementation on the same unrounded times in tick units.
        expected = floor_table(A[i] * 100000, B[i] * 100000, qa[i] * 100000, qb[i] * 100000, H)
        assert np.max(abs(expected - ratios[i])) < 1e-10
    assert np.max(period(eb) - up) < 1e-8
    assert np.max(rhs - tau[:, None, None]) < 1e-8
    assert np.max(ratios - actual[:, None, None]) < 1e-8
    print(
        "model H",
        H,
        "scenes",
        n,
        "signed comparisons",
        int((d < 0).sum()),
        "negative",
        int((d >= 0).sum()),
        "positive",
        "min phase margin",
        np.min(actual - ratios.max(axis=(1, 2))),
    )


if __name__ == "__main__":
    adverse()
    for H in [0, 50]:
        random(2026 + H, 100000, H)
