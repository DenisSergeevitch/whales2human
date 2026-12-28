"""python3 recount-years.py    the same question from the tables of another author (#2986, ../whale-minutes) and by a rule of its own. After the score, no vote

A whale's way: straight line through its places on the map, one place a minute, from bearing and range there, turned to north with #3158.
Alike = mean cosine between two ways times both speeds, by whole encounters."""
import collections
import csv
import datetime
import gzip

import numpy as np

NORTH = {"BLE2017-501": 8.6, "BLE2018-508": 57.2, "BLE2018-384": -132.8, "BLE2019-705": 111.6}
YEAR = {"BLE2017-501": 0, "BLE2018-508": 0, "BLE2018-384": 1, "BLE2019-705": 2}
kind = {(x["recorder"], x["day"]): x["kind"] for x in csv.DictReader(open("../whale-minutes/days.csv"))}
rows = []                                                              # year, date, hours since 2018, recording, first and last minute, bearing, east, north (m/s)
for r, north in NORTH.items():
    L = collections.defaultdict(list)
    for x in csv.DictReader(gzip.open(f"../whale-minutes/minutes/{r}.csv.gz", "rt")):
        day = x["recording"][:8]
        if x["range"] and 150 < float(x["range"]) < 4000 and kind.get((r, day)) != "other" and not (r == "BLE2018-384" and day >= "20191003"):
            t = np.radians(float(x["bearing"]) - north)
            L[x["recording"], x["whale"]].append((int(x["minute"]), float(x["range"]) * np.sin(t), float(x["range"]) * np.cos(t), float(x["bearing"])))
    for (rec, _), p in L.items():
        p = np.array(p)
        if len(p) >= 4:
            v = np.polyfit(p[:, 0] * 60, p[:, 1:3], 1)[0]
            if np.hypot(*v) < 4:
                t = datetime.datetime.strptime(rec[:15], "%Y%m%dT%H%M%S") - datetime.datetime(2018, 1, 1)
                rows.append((YEAR[r], t.days, t.total_seconds() / 3600, hash((r, rec)), p[0, 0], p[-1, 0], np.median(p[:, 3]), *v))
X = np.array(sorted(rows, key=lambda q: q[2]), float)
unit = np.cumsum(np.r_[0, np.diff(X[:, 1]) > 2]).astype(int)
v, h = X[:, 7:], X[:, 2]
clock = abs((h[:, None] - h[None] + 12) % 24 - 12)
side = abs((X[:, None, 6] - X[None, :, 6] + 180) % 360 - 180)
both = np.minimum(X[:, None, 5], X[None, :, 5]) - np.maximum(X[:, None, 4], X[None, :, 4])
P, n, rng = v @ v.T / 2, unit.max() + 1, np.random.default_rng(1)
many = 1 / np.sqrt(np.unique(X[:, 3], return_inverse=True, return_counts=True)[2][np.unique(X[:, 3], return_inverse=True)[1]])
one = np.eye(n)[unit]
print(len(X), "whales with places in four minutes or more,", n, "encounters")
for name, use in (("two whales of one recording, 12 degrees apart", (X[:, None, 3] == X[None, :, 3]) & (side >= 12) & (both >= 2)), ("another year, same hour", (X[:, None, 0] != X[None, :, 0]) & (clock <= 1)),
                  ("another year, same half-day tide", (X[:, None, 0] != X[None, :, 0]) & (abs((h[:, None] - h[None] + 6.2103) % 12.4206 - 6.2103) <= 1)),
                  ("another year, same daily tide", (X[:, None, 0] != X[None, :, 0]) & (abs((h[:, None] - h[None] + 11.96725) % 23.9345 - 11.96725) <= 1))):
    W = np.outer(many, many) * use
    A, T = one.T @ W @ one, one.T @ (W * P) @ one
    k = np.stack([np.bincount(q, minlength=n) for q in rng.integers(n, size=(4000, n))]).astype(float)
    a, b = ((np.diag(A), np.diag(T)) if name.startswith("two") else (None, None))
    x = (k @ b) / np.maximum(k @ a, 1e-9) if a is not None else np.einsum("ni,ij,nj->n", k, T, k) / np.maximum(np.einsum("ni,ij,nj->n", k, A, k), 1e-9)
    print(f"  {name:46s} {int(use.sum() // 2):6d} pairs: {T.sum() / A.sum():+.3f} ({np.percentile(x, 2.5):+.3f} to {np.percentile(x, 97.5):+.3f}, not widened)")
