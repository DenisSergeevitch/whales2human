"""Second program for meet.py and first.py, sharing no code with them. recount_two.py meet|first gps.csv [depth archive]"""
import itertools
import sys
import zipfile

import numpy as np
import pandas as pd

ID, T0 = "individual-local-identifier", pd.Timestamp("2007-01-01")
d = pd.read_csv(sys.argv[2], dtype={ID: str})
d = d[(d["manually-marked-outlier"].astype(str).str.lower() != "true") & d["location-lat"].notna() & (d["gps:satellite-count"] >= 5)].copy()
d["h"] = (pd.to_datetime(d["timestamp"]) - T0).dt.total_seconds() / 3600
d["x"], d["y"] = (d["location-long"] + 111.5) * 111.195 * np.cos(np.radians(27.5)), (d["location-lat"] - 27.5) * 111.195
K = 1 if sys.argv[1] == "meet" else 2                                      # steps per hour
pos = {}
for k, g in d.sort_values("h").groupby(ID):
    g = g[["h", "x", "y"]].drop_duplicates("h").to_numpy()
    while len(g) > 2:
        s = np.linalg.norm(np.diff(g[:, 1:], axis=0), axis=1) / np.maximum(np.diff(g[:, 0]), .1)
        b = [i for i in range(1, len(g) - 1) if s[i - 1] > 15 and s[i] > 15]
        if not b:
            break
        g = np.delete(g, b[0], axis=0)
    n = np.arange(int(np.ceil(g[0, 0] * K)), int(g[-1, 0] * K) + 1)
    p = np.array([np.interp(n / K, g[:, 0], g[:, c]) for c in (1, 2)]).T
    j = np.clip(np.searchsorted(g[:, 0], n / K), 1, len(g) - 1)
    p[g[j, 0] - g[j - 1, 0] > 1.5] = np.nan
    pos[k] = pd.DataFrame(p, index=n)
news = {k: ((p.shift(-K) - p) - .94 * (p - p.shift(K)) + .25 * (p - p.shift(3 * K)) / 3).dropna() for k, p in pos.items()}
rng = np.random.default_rng(12)
cor = lambda a, b: (a * b).sum() / np.sqrt((a ** 2).sum() * (b ** 2).sum())


def close(a, b, i):
    return i[np.hypot(*(pos[a].reindex(i) - pos[b].reindex(i)).to_numpy().T) < 5]


if sys.argv[1] == "meet":
    z = zipfile.ZipFile(sys.argv[3])
    f = [x for x in z.namelist() if x.endswith("accessory.csv") and "MACOSX" not in x][0]
    up = {}
    for q in pd.read_csv(z.open(f), usecols=[ID, "timestamp", "bar:barometric-depth"], dtype={ID: str}, chunksize=3_000_000):
        s = (pd.to_datetime(q["timestamp"], format="%Y-%m-%d %H:%M:%S.%f") - T0).dt.total_seconds().round().astype(int)
        for k, i in q.groupby(ID).indices.items():
            up.setdefault(k, []).append(pd.Series(-q["bar:barometric-depth"].to_numpy()[i] < 10, index=s.to_numpy()[i]))
    up = {k: pd.concat(v) for k, v in up.items()}
    up = {k: v[~v.index.duplicated()] for k, v in up.items()}
    R = []
    for a, b in itertools.combinations(sorted(set(news) & set(up)), 2):
        i = news[a].index.intersection(news[b].index)
        for h in close(a, b, i) if len(i) else []:
            s = np.arange((h - 1) * 3600, (h + 1) * 3600)
            x, y = up[a].reindex(s), up[b].reindex(s)
            if x.notna().sum() >= 7180 and y.notna().sum() >= 7180:
                R.append((news[a].loc[h].to_numpy(), news[b].loc[h].to_numpy(), ((x == True) & (y == True)).sum() / 60, a + b))  # noqa: E712
    A, B, J = np.array([r[0] for r in R]), np.array([r[1] for r in R]), np.array([r[2] for r in R])
    m = J >= np.median(J)
    real = cor(A[m], B[m]) - cor(A[~m], B[~m])
    null = []                                                              # chance: the joint times are moved round within each pair
    w = np.array([r[3] for r in R])
    for _ in range(3000):
        o = J.copy()
        for x in np.unique(w):
            o[w == x] = np.roll(o[w == x], rng.integers((w == x).sum()))
        q = o >= np.median(J)
        null.append(cor(A[q], B[q]) - cor(A[~q], B[~q]))
    print(f"{len(R)} pair-hours, much {cor(A[m], B[m]):+.2f}, little {cor(A[~m], B[~m]):+.2f}, difference {real:+.2f}, two-sided p {(1 + (np.abs(null) >= abs(real)).sum()) / 3001:.3f}; under one minute {cor(A[J < 1], B[J < 1]):+.2f} on {(J < 1).sum()}")
else:
    s, null = 0, np.zeros(5000)
    for a, b in itertools.combinations(news, 2):
        i = news[a].index.intersection(news[b].index)
        i = close(a, b, i) if len(i) else i
        if len(i) < 15:
            continue
        A, B, n = news[a], news[b], np.sqrt((news[a].loc[i] ** 2).to_numpy().sum() * (news[b].loc[i] ** 2).to_numpy().sum())
        near = lambda X: close(a, b, X)
        v = {}
        for sign, X, Y in ((1, A, B), (-1, B, A)):
            j = near(X.index[X.index.isin(Y.index - 1)])                   # X now, Y half an hour later, close at the time of the first
            c = (X.loc[j].to_numpy() * Y.loc[j + 1].to_numpy()).sum(1) / n
            for q, y in zip(j // 12, c):
                v[q] = v.get(q, 0) + sign * y
        v = np.array(list(v.values()))
        s += abs(v.sum()); null += np.abs(rng.choice([-1., 1.], (5000, len(v))) @ v)
        print(f"  {a}-{b}: second whale later less earlier {v.sum():+.2f}")
    print(f"sum of leads {s:.2f}, by chance {null.mean():.2f}, p {(1 + (null >= s).sum()) / 5001:.4f}")
