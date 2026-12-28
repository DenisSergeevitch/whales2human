import csv, hashlib, sys, importlib.util
from pathlib import Path
from statistics import median
import numpy as np

root = Path(sys.argv[1])


def module(name, pin):
    code = root / (name + ".py")
    if hashlib.sha256(code.read_bytes()).hexdigest() != pin:
        raise ValueError(name)
    spec = importlib.util.spec_from_file_location(name, code)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


g = module(
    "regroup", "1900bd3bd457ba1c9a5522509f9c8f971c9cb1163f115478780929bc6644dd49"
)
mod = g.original(root)


def index(name, pin):
    g.checked(root / name, pin)
    with (root / name).open() as h:
        return {r["utc"]: r for r in csv.DictReader(h)}


short = index(
    "shortlist.csv", "bb655907e3574168c986cba514fe7b448bdf7188d56ed0396ee5dd1a70d290a4"
)
assert len(short) == 17
A, B = [mod.load(root, k)[2] for k in [mod.A, mod.B]]


def original(r):
    a, b = [mod.active(src[r[k]], g.offset(r, k)) for k, src in [("A", A), ("B", B)]]
    q = g.pairs(mod, a, b)
    assert str(min(q, default="")) == r["group"]
    return a, b, q


def ray(values):
    az, el = np.radians(np.array(values)).T
    vec = np.array(
        [
            (np.cos(el) * np.cos(az)).sum(),
            (np.cos(el) * np.sin(az)).sum(),
            np.sin(el).sum(),
        ]
    )
    return vec / np.linalg.norm(vec)


def track(r):
    a, b, q = original(r)
    key = min(q)
    for j, (u, v) in enumerate(zip(*map(mod.split_bins, q[key]))):
        if min(len(u), len(v)) < 2:
            continue
        vec = []
        delays = []
        for h, i, k in zip([u, v], key[::2], key[1::2]):
            vec.append(
                [ray([a[0][i][x] for x, y in h]), ray([b[0][k][y] for x, y in h])]
            )
            delays.append(median(x - y for x, y in h) / 1000)
        yield j, np.array(vec), np.array(delays)


def solve(V, D, L, tol, reverse=False):
    z = V[:, :, :, 2]
    slope = (V[:, :, :, 0] + 1j * V[:, :, :, 1]) / z
    v = (
        slope[None, :, :, 0]
        - slope[None, :, :, 1] * np.exp(1j * np.radians(np.arange(360)))[:, None, None]
    )
    mag = np.abs(v)
    e = v / np.maximum(mag, 1e-12)
    centre = e.sum(axis=(1, 2))
    h = L / np.maximum(mag, 1e-12)
    pred = h * (1 / z[:, :, 0] - 1 / z[:, :, 1]) / 1.5
    diff = pred[:, :, 0] - pred[:, :, 1] - (D[:, 0] - D[:, 1]) * (-1 if reverse else 1)
    error = np.abs(np.angle(e * np.conj(centre[:, None, None]), deg=True))
    bounds = (mag > 0) & (h <= 868) & (h * np.abs(slope).max(axis=2) <= 4000)
    keep = (
        (abs(centre) > 1e-10)
        & (bounds & (error <= tol)).all(axis=(1, 2))
        & (np.abs(diff) <= tol).all(axis=1)
    )
    return np.flatnonzero(keep), 868 - h[keep]


def control():
    xyz = np.array([[500.0, 500.0, 350.0], [-400.0, 700.0, 250.0]])
    vectors = xyz[:, None, :] - np.array([[0.0, 0.0, 0.0], [280.0, 0.0, 0.0]])
    lengths = np.linalg.norm(vectors, axis=2)
    a = vectors / lengths[:, :, None]
    d = (lengths[:, 0] - lengths[:, 1]) / 1.5
    ids, depth = solve(np.stack([a] * 3), np.stack([d] * 3), 280, 10)
    assert ids[0] == 0 and np.allclose(depth[0], 868 - xyz[:, 2])
    print("control true yaw and both depths recovered, admissible yaws", len(ids))


control()
results = []
for r in g.cases(root):
    if not r["group"]:
        continue
    t = r["start_utc"]
    bins = [(v, d) for j, v, d in track(r) if v[:, :, 2].min() > np.sin(np.radians(2))]
    for L in (89.037, 250, 280):
        row = dict(utc=t, short=int(t in short), bins=len(bins), L=L)
        for tol in (10, 20):
            for flip in (False, True):
                key = ("rev" if flip else "ok") + str(tol)
                row[key] = ""
                row[key + "_depths"] = ""
                if len(bins) < 3:
                    continue
                V, D = map(np.array, zip(*bins))
                ids, z = solve(V, D, L, tol, flip)
                row[key] = len(ids)
                if len(ids):
                    row[key + "_depths"] = " ".join(
                        "%.1f..%.1f" % (u.min(), u.max()) for u in z.transpose(2, 0, 1)
                    )
        results.append(row)
with (Path(sys.argv[2]) / "geometry.csv").open("w") as f:
    w = csv.DictWriter(f, fieldnames=list(results[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(results)
print("short L minutes eligible ok10 rev10 ok20 rev20 dates_ok10")
for b in [1, 0]:
    for L in (89.037, 250, 280):
        v = [r for r in results if r["short"] == b and r["L"] == L]
        z = [r for r in v if r["bins"] >= 3]
        print(
            b,
            L,
            len(v),
            len(z),
            *[sum(r[k] > 0 for r in z) for k in ("ok10", "rev10", "ok20", "rev20")],
            sorted({r["utc"][:10] for r in z if r["ok10"]}),
        )
        if b:
            for r in z:
                if r["ok20"]:
                    print(r["utc"], r["ok10"], r["ok20"], r["ok10_depths"])
assert len(results) == 3 * 143

# Post hoc consistency at the single strict shortlisted time. No refit.
# Independent real-valued rotations and slant distances.
for r in g.cases(root):
    if r["start_utc"] != "2019-11-02T17:46:27Z":
        continue
    bins = [(v, d) for j, v, d in track(r) if v[:, :, 2].min() > np.sin(np.radians(2))]
    V, D = map(np.array, zip(*bins))
    for L in (250, 280):
        ids, _ = solve(V, D, L, 10)
        spreads = []
        for angle in ids:
            c, p = np.cos(np.radians(angle)), np.sin(np.radians(angle))
            slope = V[:, :, :, :2] / V[:, :, :, 2, None]
            u = slope[:, :, 0] - slope[:, :, 1] @ np.array([[c, p], [-p, c]])
            height = L / np.linalg.norm(u, axis=-1)
            ranges = np.sqrt(
                (np.linalg.norm(slope, axis=-1) ** 2 + 1) * height[:, :, None] ** 2
            )
            bias = D - (ranges[:, :, 0] - ranges[:, :, 1]) / 1.5
            assert np.all(np.abs(bias[:, 0] - bias[:, 1]) <= 10)
            spreads.append(float(np.ptp(bias)))
        print(
            "post hoc",
            L,
            "yaw degrees",
            ids.tolist(),
            "clock spans ms %.3f..%.3f" % (min(spreads), max(spreads)),
            "at most 10",
            sum(x <= 10 for x in spreads),
        )
