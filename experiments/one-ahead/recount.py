"""Second program, no shared code. recount.py GOM/gps.csv

Pandas merge by time. B's next hour against B's last hour, last three hours and the companion's last hour, all from fixes with at
least five satellites. Plain least squares on odd days, scored on even days, and the other way round. Chance: the companion's
last hours taken from another time of its own record, 12 hours or more away, order kept."""
import sys

import numpy as np
import pandas as pd

d = pd.read_csv(sys.argv[1], low_memory=False)
d = d[(d["gps:satellite-count"] >= 5) & d["location-lat"].notna()]
d["h"] = pd.to_datetime(d["timestamp"], format="mixed").astype("datetime64[ns]").astype("int64") / 3.6e12


def track(w):
    q = d[d["individual-local-identifier"] == w].sort_values("h").drop_duplicates("h")
    z = (q["location-long"].to_numpy() + 88) * 111.195 * np.cos(np.radians(28.3)) + 1j * (q["location-lat"].to_numpy() - 28.3) * 111.195
    h = q["h"].to_numpy()
    v = np.abs(np.diff(z) / np.maximum(np.diff(h), .1))
    ok = ~((np.r_[0, v] > 15) & (np.r_[v, 0] > 15))
    return h[ok], z[ok]


def speed(h, z, i, back):
    """over about `back` hours up to each fix i (forward if negative)"""
    j = np.abs(h[None] - (h[i] - back)[:, None]).argmin(1)
    dt = h[i] - h[j]
    return np.where((np.abs(dt) >= .65 * abs(back)) & (np.abs(dt) <= 1.7 * abs(back)), (z[i] - z[j]) / np.where(dt == 0, 1, dt), np.nan)


names, S = ("2003GoM-Pma-00843", "2013GoM-Pma-00840"), []
T = {w: track(w) for w in names}
for b, a in (names, names[::-1]):
    (h, z), (g, y) = T[b], T[a]
    i = np.arange(len(h))
    n = np.searchsorted(g, h, "right") - 1
    ok = (n >= 0) & (h - g[np.maximum(n, 0)] <= .75)
    ok &= np.abs(y[np.maximum(n, 0)] - z) < 5
    c = speed(g, y, np.arange(len(g)), 1.)
    S.append(pd.DataFrame({"h": h, "y": speed(h, z, i, -1.), "x1": speed(h, z, i, 1.), "x3": speed(h, z, i, 3.), "c": np.where(ok, c[np.maximum(n, 0)], np.nan), "b": b}).dropna())
Q = pd.concat(S)
day = (Q.h // 24).astype(int).to_numpy() % 2
y, X, c = Q.y.to_numpy(), Q[["x1", "x3"]].to_numpy(), Q.c.to_numpy()


def fit(X, y):                                                                # real weights for complex velocities
    return np.linalg.solve((X.conj().T @ X).real, (X.conj().T @ y).real)


def removed(c, who=slice(None)):
    e0 = e1 = 0
    Z = np.c_[X, c][who]
    dy, yy = day[who], y[who]
    for s in (0, 1):
        t, u = dy == s, dy != s
        e0 += (abs(yy[u] - Z[u][:, :2] @ fit(Z[t][:, :2], yy[t])) ** 2).sum()
        e1 += (abs(yy[u] - Z[u] @ fit(Z[t], yy[t])) ** 2).sum()
    return 1 - e1 / e0


rng = np.random.default_rng(8)
size = {b: int((Q.b == b).sum()) for b in names}
for name, k in (("both", np.ones(len(Q), bool)), *((f"forecast of {b}", (Q.b == b).to_numpy()) for b in names)):
    null = []
    for _ in range(999):
        m = c.copy()
        for b in names:
            j = np.flatnonzero((Q.b == b).to_numpy())
            m[j] = np.roll(c[j], rng.integers(20, len(j) - 20))
        null.append(removed(m, k))
    r = removed(c, k)
    print(f"{name}: {k.sum()} forecasts, the companion removes {r:+.1%} of the error, weight {fit(np.c_[X, c][k], y[k])[-1]:+.2f}; moved in time {np.mean(null):+.1%} (to {np.percentile(null, 95):+.1%}), p {(1 + (np.array(null) >= r).sum()) / 1000:.3f}")
