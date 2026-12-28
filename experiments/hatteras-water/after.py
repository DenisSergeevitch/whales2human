"""Looks made after the score was known. None of them had a vote.

    python3 after.py"""
import numpy as np

import water as w

W, D, rng = w.water(), w.Data(), np.random.default_rng(4)
series = W["a6_mean"]
U, z = D.of(series), D.z
p = D.across(U)

v = np.array(list(series.values()))
half = [np.mean((x * np.exp(-0.25j * np.pi)).real > 0) for x in (v, U)]
print(f"The usual water at A6, 40 to 230 m: mean {v.mean().real:+.2f} m/s east and {v.mean().imag:+.2f} north, towards the north-eastern half of the compass in {half[0]:.0%} of all hours and at {half[1]:.0%} of the whales")

print("How often do whales score this low with the water of another time?")
v, x = w.value(D, z, U), w.strangers(D, z, series, rng)
print(f"    {v:+.3f}: {(x <= v).mean():.1%} of {len(x)} shifts are as low or lower, {(x >= v).mean():.1%} as high or higher")

print("How much of the likeness of two whales in one recording goes away when the water is taken out, at its best strength in the same draw?")
for apart in (12, 6):
    i, j = np.triu_indices(len(D.X), 1)
    side = np.angle(D.side)
    c = np.cos(side[i] - side[j])
    first, last = (np.array([q[k] for q in D.X]) for k in ("first", "last"))
    k = (D.rec[i] == D.rec[j]) & (c < np.cos(np.radians(apart))) & (np.minimum(last[i], last[j]) - np.maximum(first[i], first[j]) >= 2)
    i, j, c = i[k], j[k], c[k]
    unit, n = D.unit[i], D.unit.max() + 1
    add = lambda q, m: np.bincount(m, q, n)  # noqa: E731
    sums = [add(D.w * z * p, D.unit), add(D.w * p * p, D.unit), add(c * z[i] * z[j], unit), add(c * (z[i] * p[j] + z[j] * p[i]), unit), add(c * p[i] * p[j], unit)]

    def share(m):
        zp, pp, zz, cross, ww = (m @ q for q in sums)
        b = zp / pp
        return (b * cross - b * b * ww) / zz

    draws = share(rng.multinomial(n, np.full(n, 1 / n), size=w.DRAWS))
    has = np.bincount(unit, abs(c * z[i] * z[j]), n)
    has = has[has > 0]
    lo, hi = np.percentile(draws, [2.5, 97.5])
    s, f = share(np.ones(n)), w.widening(has)
    print(f"    {apart} degrees apart or more: {len(i)} pairs, {len(has)} encounters worth {has.sum() ** 2 / (has**2).sum():.1f}: {s:+.0%} ({s - f * (s - lo):+.0%} to {s + f * (hi - s):+.0%})")

print("Do the whales have a usual way? Mean drift by side, and the constant velocity that fits all drifts best (in units of drift, east and north)")
A = np.c_[D.side.real, D.side.imag] * np.sqrt(D.w)[:, None]
fit = lambda q: np.linalg.lstsq(A[q], (z * np.sqrt(D.w))[q], rcond=None)[0]  # noqa: E731
units = [np.flatnonzero(D.unit == u) for u in range(D.unit.max() + 1)]
B = np.array([fit(np.concatenate([units[u] for u in rng.integers(len(units), size=len(units))])) for _ in range(1000)])
m = fit(np.arange(len(z)))
print(f"    east {m[0]:+.2f} (sd {B[:, 0].std():.2f}), north {m[1]:+.2f} (sd {B[:, 1].std():.2f})")
r = z - A / np.sqrt(D.w)[:, None] @ m
print(f"    score with the usual way taken out of the drifts: {w.value(D, r, U):+.3f}")
