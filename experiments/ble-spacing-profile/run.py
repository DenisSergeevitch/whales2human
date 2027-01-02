import csv, hashlib, sys
from pathlib import Path
import numpy as np

root = Path(sys.argv[1])


def rows(name, sha):
    f = root / name
    if hashlib.sha256(f.read_bytes()).hexdigest() != sha:
        raise ValueError(name)
    with f.open() as h:
        return list(csv.DictReader(h))


panel = rows(
    "windows.csv", "4a0d351c60d878d5cbab48e49138775f3eb6fe21816f0b52f0b7792c1fb20d49"
)
assert len(panel) == 570

from math import sin, cos, asin, sqrt, radians
from collections import Counter

catalog = {
    x["recorder"]: x
    for x in rows(
        "experiments/whale-minutes/recorders.csv",
        "637fe5fc14e8ea93b43a0b6aef68ae3355b984a856d78b776a1943786c976da1",
    )
}
(a, b), (c, d) = [
    [radians(float(catalog[t][k])) for k in ("latitude", "longitude")]
    for t in ("BLE2018-384", "BLE2019-705")
]
length = 12742000 * asin(
    sqrt(sin((c - a) / 2) ** 2 + cos(a) * cos(c) * sin((d - b) / 2) ** 2)
)
assert round(length, 3) == 89.037
r = [v for v in panel if v["d_ms"]]
day = np.array([v["day"] for v in r])
cnt = Counter(day)
X = np.array([[float(v["local_x"]), float(v["local_y"])] for v in r])
y = np.array([float(v["d_ms"]) for v in r])
w = np.array([1 / cnt[t] for t in day])
theta = np.deg2rad(np.arange(0, 360, 0.25))
U = np.stack([np.cos(theta), np.sin(theta)])
print("Catalogue m %.3f. Contrasts" % length, len(r), "of 570, dated folds", len(cnt))
print("speed day n fitted_m MAE_ms(short 250 280 free)")
for speed in (1450, 1500, 1550):
    metrics = []
    for t in sorted(cnt):
        mask = day != t
        p = X[mask] * np.sqrt(w[mask, None])
        q = y[mask] * np.sqrt(w[mask])
        free = np.linalg.lstsq(p, q, rcond=None)[0]
        assert np.allclose(free, np.linalg.solve(p.T @ p, p.T @ q))
        candidates = []
        for L in (89.037, 250, 280):
            V = U * L * 1000 / speed
            candidates.append(V[:, np.argmin(((p @ V - q[:, None]) ** 2).sum(0))])
        scores = np.abs(
            X[~mask] @ np.column_stack(candidates + [free]) - y[~mask, None]
        ).mean(0)
        metrics.append([np.linalg.norm(free) * speed / 1000, *scores])
        print(speed, t, cnt[t], *["%.3f" % z for z in metrics[-1]])
    v = np.array(metrics)
    print(
        speed,
        "free m %.3f to %.3f" % (v[:, 0].min(), v[:, 0].max()),
        "MAE",
        *["%.3f" % z for z in v[:, 1:].mean(0)],
        "free beats short",
        sum(v[:, -1] < v[:, 1]),
    )
