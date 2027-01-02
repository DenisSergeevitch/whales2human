"""Signed BLE plane-wave sensitivity on frozen T-3063 summaries."""
import csv
import hashlib
import sys
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np


def read(folder, name, digest):
    path = folder / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"unexpected input {name}")
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def axes(north):
    # Row (cos bearing, sin bearing) -> (sin compass, cos compass).
    t = np.radians(north)
    return np.array([[-np.sin(t), np.cos(t)], [np.cos(t), np.sin(t)]])


def heading(v):
    return np.degrees(np.arctan2(v[0], v[1])) % 360


def operator(x, w):
    a = x * np.sqrt(w[:, None])
    if np.linalg.matrix_rank(a) != 2:
        raise ValueError("abstain: rank below two")
    return np.linalg.pinv(a) * np.sqrt(w)


def synthetic(north):
    # Simulate two rays per trial with travel times in geographic coordinates.
    compass = np.array([[0, 180], [90, 270], [25, 120], [300, 45]])
    r = np.radians(compass)
    rays = np.stack([np.sin(r), np.cos(r)], axis=-1)
    a, b = np.array([-12., 7.]), np.array([78., -113.])
    ta = 100 - rays @ a / 1500 + 51.137
    tb = 100 - rays @ b / 1500
    lag = ta - 51 - tb
    local = np.radians(compass + north)
    xy = np.stack([np.cos(local), np.sin(local)], axis=-1)
    x = (xy[:, 0] - xy[:, 1]) @ axes(north)
    assert np.allclose(x, rays[:, 0] - rays[:, 1])
    v = operator(x, np.ones(len(x))) @ (1500 * (lag[:, 0] - lag[:, 1]))
    assert np.allclose(v, b - a) and np.isclose(heading(v), 143.13010235)


def bounds(k, v, ref, error, height):
    # In a frame parallel and perpendicular to v. The input box allows
    # different hypothetical signs at each minute, even in the same file.
    length = np.linalg.norm(v)
    along = v / length
    cross = np.array([-along[1], along[0]])
    coeff = np.stack([along, cross]) @ k
    rotation = abs((heading(v) - heading(ref) + 180) % 360 - 180)
    out = []
    for c in (1450, 1500, 1550):
        allowance = 0.010 * c + 2 * height
        p, q = allowance * np.abs(coeff).sum(axis=1)
        # Attain each projection endpoint separately at its signed box corner.
        for u, row, target in zip((along, cross), coeff, (p, q)):
            shift = k @ (allowance * np.sign(row))
            assert np.isclose(u @ shift, target)
        center = length * c / 1500
        low = max(0., center - p)
        high = np.hypot(center + p, q)
        angle = np.degrees(np.arctan2(q, low)) if low else 180.
        out.append((low, high, min(180., angle + rotation + error)))
    return min(t[0] for t in out), max(t[1] for t in out), max(t[2] for t in out)


def sector_check(k, v, ref, se, x, y, w):
    # Post hoc: maximize the signed distance beyond either edge of the
    # sector. The heading error can add se to the deviation from ref.
    cases = []
    for side in (-1, 1):
        edge = np.radians(heading(ref) + side * (20 - se))
        normal = side * np.array([np.cos(edge), -np.sin(edge)])
        for c in (1450, 1500, 1550):
            noise = np.sign(normal @ k) * (0.010 * c + 28)
            moved = v * c / 1500 + k @ noise
            # Refit the perturbed responses directly at the extreme north.
            rot = axes(111.6) @ axes(111.6 - side * se)
            direct = np.linalg.lstsq((x @ rot) * np.sqrt(w[:, None]),
                                     (y * c / 1500 + noise) * np.sqrt(w), rcond=None)[0]
            assert np.allclose(direct, moved @ rot)
            delta = side * ((heading(direct) - heading(ref) + 180) % 360 - 180)
            assert (delta > 20) == (normal @ moved > 0)
            cases.append((normal @ moved, c, side, delta))
    return max(cases)


def main(folder):
    rows = read(folder, "windows.csv", "4a0d351c60d878d5cbab48e49138775f3eb6fe21816f0b52f0b7792c1fb20d49")
    catalog = read(folder, "recorders.csv", "5c5d41b30872180a477bbbc8db9d0e9bf4c495c75f937faf2fc815b2bcb0b12e")
    rec = {r["recorder"]: r for r in catalog}
    a, b = rec["BLE2018-384"], rec["BLE2019-705"]
    north, se = float(b["north"]), float(b["north_error"])
    assert (north, se, b["north_until"]) == (111.6, 0.4, "")
    synthetic(north)
    lat, lon = np.radians([[float(r[key]) for r in (a, b)] for key in ("latitude", "longitude")])
    cat = 6371000 * np.array([(lon[1] - lon[0]) * np.cos(lat.mean()), lat[1] - lat[0]])
    assert round(np.linalg.norm(cat), 3) == 89.037
    selected = [r for r in rows if r["d_ms"]]
    assert all(r["full"] == "True" for r in selected)
    files = {}
    for r in selected:
        time = datetime.strptime(r["A"], "%Y%m%dT%H%M%SZ") + timedelta(seconds=60 * int(r["minute"]) - 51)
        assert time.strftime("%Y%m%d") == r["day"]
        for device in ("A", "B"):
            assert files.setdefault((device, r[device]), r["day"]) == r["day"]
    day = np.array([r["day"] for r in selected])
    counts = Counter(day)
    weight = np.array([1 / counts[d] for d in day])
    pairs = np.array([r["A"] + "/" + r["B"] for r in selected])
    xy = np.array([[float(r["local_x"]), float(r["local_y"])] for r in selected])
    x = xy @ axes(north)
    y = 1.5 * np.array([float(r["d_ms"]) for r in selected])
    dates = sorted(counts)
    print("windows, A candidates, linked, contrasts, file pairs with contrasts, dates")
    print(len(rows), sum(r["cand"] == "True" for r in rows), sum(r["full"] == "True" for r in rows),
          len(y), len(set(pairs)), len(dates))
    print("catalogue E N m, azimuth deg", *[f"{z:.3f}" for z in (*cat, heading(cat))])
    early, pivot, late = day < "20191105", day == "20191105", day > "20191105"
    masks = {"all": early | pivot | late, "early": early, "Nov05": pivot, "late": late}
    masks.update({"-" + d: day != d for d in dates})
    scores, limits = [], {h: [] for h in (0, 14, 32)}
    sectors = []
    theta = np.radians(np.arange(0, 360, 0.25))
    grid = np.stack([np.cos(theta), np.sin(theta)])
    print("fit dates pairs minutes E N length_m az_deg | H14 bounds m, deg about full | outside H0 H14 H32")
    for label, m in masks.items():
        w = weight[m]
        k = operator(x[m], w)
        v = k @ y[m]
        # Independent normal equations in local coordinates, then subtract north.
        local = np.linalg.solve((xy[m].T * w) @ xy[m], (xy[m].T * w) @ y[m])
        phi = np.arctan2(local[1], local[0]) - np.radians(north)
        assert np.allclose(v, np.linalg.norm(local) * np.array([np.sin(phi), np.cos(phi)]))
        if label == "all":
            ref = v
        radii = {h: bounds(k, v, ref, se, h) for h in limits}
        residual = np.abs(x[m] @ v - y[m])
        print(label, len(set(day[m])), len(set(pairs[m])), m.sum(),
              *[f"{z:.3f}" for z in (*v, np.linalg.norm(v), heading(v), *radii[14])],
              *[sum(residual > 15 + 2 * h) for h in limits])
        if label.startswith("-"):
            sectors.append(sector_check(k, v, ref, se, x[m], y[m], w))
            for h in limits:
                limits[h].append(radii[h])
            preds = [x[~m] @ vec for vec in (v, -v, cat)]
            for length in (24.935, 89.037, 250, 280):
                options = grid * length
                loss = (xy[m] @ options - y[m, None]) ** 2
                preds.append(xy[~m] @ options[:, np.argmin(w @ loss)])
            scores.append(np.abs(np.array(preds) - y[~m]).mean(axis=1) / 1.5)
    print("omission envelopes all speeds: H min_m max_m max_deg_about_full stable")
    for h, values in limits.items():
        lo, hi, angle = np.array(values).T
        print(h, f"{lo.min():.3f} {hi.max():.3f} {angle.max():.3f}", lo.min() > 89.037 and angle.max() < 20)
    print("held_date n MAE_ms free reversed catalogue 24.935 89.037 250 280")
    for d, score in zip(dates, scores):
        print(d, counts[d], *[f"{s:.3f}" for s in score])
    avg = np.mean(scores, axis=0)
    print("equal_date", *[f"{s:.3f}" for s in avg])
    assert np.array_equal(avg[[0, 4, 5, 6]].round(3), [21.658, 70.402, 21.119, 16.027])
    print("post hoc H14: omitted_day max_outside_m speed clockwise_sign example_deflection_deg")
    for d, (margin, speed, side, angle) in zip(dates, sectors):
        print(d, f"{margin:.3f}", speed, side, f"{angle:.3f}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
