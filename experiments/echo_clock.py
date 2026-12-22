"""Which alignment fits the marked surface returns? See echo-clock-plan.md."""
import argparse
import hashlib
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.io import loadmat

SHIFTS = np.array([-11.27, 0., 11.27])


def read(root):
    tables = {}
    for line in Path(__file__).with_name("echo-clock.sha256").read_text().splitlines():
        digest, name = line.split()
        path = root / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Wrong input: {name}")
        mat = loadmat(path)
        key = "echo" if name.endswith("_echo.mat") else "diving"
        tables[key] = mat[key].ravel()
    if len(tables["echo"]) != 27 or len(tables["diving"]) != 27:
        raise ValueError("Unexpected number of dives")
    for i, (e, d) in enumerate(zip(tables["echo"], tables["diving"]), 1):
        if e["dive_no"].item() != i or d["name"].item() != "sw17_196a" or d["depth_fs"].item() != 25:
            raise ValueError(f"Check dive {i}")
        p = d["depth_data"].ravel()
        t0 = d["dive_start"].item()
        gap = len(p) - (d["dive_end"].item()-t0)*25
        yield i, e, t0, p, gap


def knots(cells, row):
    if cells.size == 0 or (cells.dtype.kind == "f" and np.isnan(cells).all()):
        return []
    if cells.dtype.kind != "O":
        raise ValueError("Unexpected return field")
    points = []
    for j, a in enumerate(cells.ravel(), 1):
        if not a.size:
            continue
        if a.ndim != 2 or a.shape[1] != 3:
            raise ValueError("Unexpected knot array")
        points.append((j, *a[row, :2]))
    return points


def residuals(points, clicks, t0, p, speed, adjust, counts):
    clean = [(j, t, d) for j, t, d in points if np.isfinite([t, d]).all() and d > 0]
    counts["invalid"] += len(points)-len(clean)
    mult = Counter(t for _, t, _ in clean)
    cl = np.sort(clicks[np.isfinite(clicks)])
    grid = t0 + np.arange(len(p))/25
    used = []
    for j, t, d in clean:
        if mult[t] > 1:
            counts["repeated"] += 1
            continue
        k = cl.searchsorted(t)
        if not np.any(abs(cl[max(0, k-1):k+1]-t) <= .001):
            counts["no_click"] += 1
            continue
        times = t + SHIFTS + adjust
        depths = np.interp([times, times+d], grid, p, left=np.nan, right=np.nan)
        if not np.isfinite(depths).all():
            counts["coverage"] += 1
            continue
        used.append((j, speed*d/2 - depths.mean(axis=0)))
    counts["covered"] += len(used)
    return used


def margin(x):
    mean = np.mean(x, axis=0)
    return min(mean[0], mean[2])-mean[1]


def score(dives, kind="surface", row=0, speed=1500., adjust=0., details=False):
    print(kind, "knot", row, "speed", speed, "lookup adjustment", adjust)
    counts = Counter()
    scores = {}
    worst = []
    for i, e, t0, p, gap in dives:
        points = knots(e[kind], row)
        counts["cells"] += len(points)
        if abs(gap) > 1.00001:
            print("drop dive", i, "sample difference", round(gap))
            counts["duration"] += len(points)
            continue
        if not points:
            counts["empty_dives"] += 1
            continue
        used = residuals(points, e["CLclean"], t0, p, speed, adjust, counts)
        if len(used) < 5:
            print("below floor", i, len(points), len(used))
            counts["below_floor"] += len(used)
            continue
        r = np.array([v for _, v in used])
        med = np.median(r, axis=0)
        raw, dev = np.median(abs(r), axis=0), np.median(abs(r-med), axis=0)
        scores[i] = (raw, dev)
        print("dive", i, "tracks", len(points), len(used), "raw", *raw.round(6),
              "centered", *dev.round(6))
        for j, v in used:
            worst.append((abs(v[1]), i, j, v[1]))
            if details:
                print("residual", i, j, *v.round(6))
    print("flow", dict(counts), "scored", len(worst), "dives", len(scores))
    if worst:
        print("worst absolute, dive, cell, signed", *max(worst))
    if not scores:
        print("inconclusive")
        return
    raw, dev = np.array(list(scores.values())).transpose(1, 0, 2)
    print("mean raw", *raw.mean(0), "centered", *dev.mean(0))
    print("margins", margin(raw), margin(dev))
    first = np.array(list(scores)) <= 13
    enough = len(scores) >= 5 and len(worst) >= 50 and first.any() and (~first).any()
    if len(dev) > 1:
        omit = [margin(np.delete(dev, j, axis=0)) for j in range(len(dev))]
        print("omission range", min(omit), max(omit))
    if first.any() and (~first).any():
        halves = [margin(dev[first]), margin(dev[~first])]
        print("halves", *halves)
    if not enough:
        print("inconclusive")
        return
    ok = margin(raw) > 0 and margin(dev) >= 1 and min(omit+halves) > 0
    print("passes" if ok else "fails")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    data = list(read(args.root))
    print("Order: -11.27 s, zero, +11.27 s")
    score(data, details=args.details)
    score(data, row=-1)
    for c in (1480., 1530.):
        score(data, speed=c)
    score(data, adjust=.04)
    for label in ("bottom", "prey"):
        score(data, kind=label)
