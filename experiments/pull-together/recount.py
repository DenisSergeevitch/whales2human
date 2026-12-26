"""Second program, no shared code and no forecast: what becomes of the distance? recount.py GOM/gps.csv [whale whale]

Distance of the pair whenever both have a fix within 10 minutes. If nothing draws them together, the change of the vector between
them does not depend on the vector. Slope of the change over 1, 2, 3, 6 and 12 hours on the vector itself, the vector taken from
the pair of fixes before the first one, so that errors of a fix do not enter both sides. Chance: directions turned by day halves."""
import sys

import numpy as np
import pandas as pd

d = pd.read_csv(sys.argv[1], low_memory=False)
d = d[(d["gps:satellite-count"] >= 5) & d["location-lat"].notna()]
d["h"] = pd.to_datetime(d["timestamp"], format="mixed").astype("datetime64[ns]").astype("int64") / 3.6e12
Z = {}
for w in sys.argv[2:4] or ("2003GoM-Pma-00843", "2013GoM-Pma-00840"):
    q = d[d["individual-local-identifier"].astype(str) == w].sort_values("h").drop_duplicates("h")
    Z[w] = q["h"].to_numpy(), (q["location-long"].to_numpy() - d["location-long"].median()) * 97.9 + 1j * (q["location-lat"].to_numpy() - 28.3) * 111.195
(h, a), (g, b) = Z.values()
j = np.abs(g[None] - h[:, None]).argmin(1)
ok = np.abs(g[j] - h) < 1 / 6
t, v = h[ok], (b[j] - a)[ok]
v, t = v[np.abs(v) < 30], t[np.abs(v) < 30]
print(f"{len(t)} moments with both; distance km: quartiles {np.percentile(np.abs(v), [25, 50, 75]).round(1)}, over 5 km {np.mean(np.abs(v) > 5):.0%}")
rng = np.random.default_rng(1)
for lag in (1, 2, 3, 6, 12):
    X, Y, B = [], [], []
    for i in range(1, len(t)):
        if t[i] - t[i - 1] > 1:
            continue
        k = np.abs(t - t[i] - lag).argmin()
        if abs(t[k] - t[i] - lag) < .3 * min(lag, 2) and k > i:
            X.append(v[i - 1]); Y.append(v[k] - v[i]); B.append(int(t[i] // 12))
    if len(X) < 20:
        print(f"  {lag:2d} h: {len(X)} moments, too few")
        continue
    X, Y, B = np.array(X), np.array(Y), np.unique(B, return_inverse=True)[1]
    s = lambda x: (x.conj() * Y).real.sum() / (np.abs(x) ** 2).sum()
    null = np.array([s(X * np.exp(1j * rng.uniform(0, 2 * np.pi, B.max() + 1)[B])) for _ in range(1999)])
    print(f"  {lag:2d} h: the vector shrinks by {-s(X):+.0%} ({len(X)} moments), by chance to {-np.percentile(null, 5):+.0%}, p {(1 + (null <= s(X)).sum()) / 2000:.4f}")
