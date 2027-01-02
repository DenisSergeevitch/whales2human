"""Atlantic to Hawaii transfer. Arguments ADEON S08K REPO."""

import csv
import hashlib
import io
import runpy
import sys
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from itertools import combinations
from pathlib import Path

import numpy as np

ade, root, repo = map(Path, sys.argv[1:4])
hawaii = defaultdict(list)
recount = {}
floating = "--float" in sys.argv[3:]
experiments = repo / "experiments"
follow = runpy.run_path(str(experiments / "beat_pace.py"))["follow"]
ts, ds = (1, 1) if floating else (100000, 10000)


def valid(t, z):
    if len(t) < 11:
        return
    gaps = np.diff(t)
    g = gaps[(gaps >= 0.30 * ts) & (gaps <= 2 * ts)]
    if len(g) < 10:
        return
    med = np.median(g)
    n = np.count_nonzero((g >= 0.75 * med) & (g <= 1.25 * med))
    if n < 10 or n * 5 < 3 * len(gaps):
        return
    center = np.median(z)
    if np.median(abs(z - center)) <= 0.10 * ds:
        return center


def pace(data, start):
    times = data[0]
    i, j = times.searchsorted([start * ts, (start + 20) * ts])
    gaps = np.diff(times[i:j])
    g = gaps[(gaps >= 0.30 * ts) & (gaps <= 2 * ts)]
    m = np.median(g)
    g = g[(g >= m * 0.75) & (g <= m * 1.25)]
    z = np.log(g / ts)
    return np.array(
        [np.log(np.median(g) / ts), np.median(abs(z - np.median(z))), len(g) / len(gaps), j - i]
    )


def flag(x, y):
    lags = np.subtract.outer(x, y).ravel()
    a = np.sort(lags[abs(lags) <= 3 * ts])
    needed = (min(len(x), len(y)) + 4) // 5
    return len(a) >= needed and np.any(a[needed - 1 :] <= a[: len(a) - needed + 1] + 0.005 * ts)


def count(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path)
    raw = np.load(path, allow_pickle=False).astype(np.int64)
    time, delay = (raw / [1e5, 1e4]).T
    tracks = sorted(follow(time, delay), key=lambda v: v[0])
    clocks, dirs = (time, delay) if floating else raw.T
    bins = defaultdict(dict)
    kept = {}
    for key, ix in enumerate(tracks):
        ix = ix[np.r_[True, np.diff(clocks[ix]) > 0.030 * ts]]
        t, z = clocks[ix], dirs[ix]
        kept[key] = t, z
        for start in np.unique((t // (20 * ts)).astype(int) * 20):
            i, j = t.searchsorted([start * ts, (start + 20) * ts])
            center = valid(t[i:j], z[i:j])
            if center is not None:
                bins[start][key] = center
    stats = Counter()
    last = {}
    for cutoff in range(60, int(time[-1]) - 21, 20):
        left, right = bins[cutoff - 40], bins[cutoff - 20]
        pool = sorted(
            k for k in left.keys() & right.keys() if abs(left[k] - right[k]) <= 0.5 * ds
        )

        def separated(a, b):
            return min(abs(left[a] - left[b]), abs(right[a] - right[b])) >= 0.5 * ds

        for b in pool:
            candidates = [k for k in pool if separated(k, b)]
            if not candidates:
                continue
            stats["pairs"] += 1

            def distance(k):
                return abs(right[k] - right[b])

            a = min(candidates, key=distance)
            choices = [k for k in candidates if separated(a, k)]
            if not choices:
                continue
            c = max(choices, key=distance)
            if distance(c) - distance(a) < 0.25 * ds:
                continue
            past = []
            for k in (a, b, c):
                i, j = kept[k][0].searchsorted([(cutoff - 40) * ts, cutoff * ts])
                past.append(kept[k][0][i:j])
            flagged = any(flag(x, y) for x, y in combinations(past, 2))
            t, z = kept[b]
            i, j = t.searchsorted([(cutoff + 2) * ts, (cutoff + 22) * ts])
            available = valid(t[i:j], z[i:j]) is not None
            if available and not flagged:
                x, y, z = (pace(kept[k], cutoff - 20) for k in (a, b, c))
                dx, dy, dz = (
                    cur - pace(kept[k], cutoff - 40) for k, cur in zip((a, b, c), (x, y, z))
                )
                change = pace(kept[b], cutoff + 2)[0] - y[0]
                first, directions = [], []
                for key in (b, a, c):
                    times, delays = kept[key]
                    first.append(times[0] / ts)
                    for start in [cutoff - 40, cutoff - 20]:
                        sel = (times >= start * ts) & (times < (start + 20) * ts)
                        values = delays[sel]
                        center = np.median(values)
                        directions.extend([center / ds, np.median(abs(values - center)) / ds])
                key = (path.stem, cutoff, *first)
                assert key not in recount
                recount[key] = [
                    *y, *dy, x[0], x[2], z[0], z[2], (dx[0] + dz[0]) / 2,
                    dx[0], dz[0], change, *directions,
                ]
                hawaii[path.stem].append(
                    [
                        *y,
                        *dy,
                        x[0],
                        x[2],
                        z[0],
                        z[2],
                        (dx[0] + dz[0]) / 2,
                        dx[0] - dz[0],
                        change,
                    ]
                )
            for category in ["before"] if flagged else ["before", "after"]:
                stats[category] += 1
                if not available:
                    stats[category + "_missing"] += 1
                for name in ["history"] if not available else ["history", "available"]:
                    key = category + "_" + name + "_disjoint"
                    if cutoff - last.get(key, -100) >= 62:
                        last[key] = cutoff
                        stats[key] += 1
    print(path.stem, dict(stats))
    return stats


total = Counter()
for row in (experiments / "beat-pace.sha256").read_text().splitlines():
    h, name = row.split()
    if name not in {"2017-07-16.npy", "2017-07-31.npy", "2017-09-18.npy", "2017-10-28.npy"}:
        raise ValueError(name)
    total.update(count(root / name, h))
print("total", dict(total))


with (Path(__file__).resolve().parents[1] / "targets.csv").open() as f:
    rows = csv.reader(f)
    next(rows)
    errors = []
    for day, t, b, a, c, *values in rows:
        key = (day, int(t), float(b), float(a), float(c))
        errors.append(np.abs(np.array(values, float) - recount.pop(key)))
    print("targets matched", len(errors), "largest difference", np.max(errors))
    assert not recount and len(errors) == 137 and np.max(errors) < 1e-8
if "--rows-only" in sys.argv:
    sys.exit(0)

old = sys.argv
sys.argv = ["verify.py", str(ade), "--score"]
try:
    with redirect_stdout(io.StringIO()):
        atl = runpy.run_path(str(Path(__file__).resolve().parents[1] / "ade/verify.py"))[
            "responses"
        ]
finally:
    sys.argv = old
groups = [
    np.array(rows)[:, [0, 1, 2, 3, 7, 8, 9, 10, 19, 20, 25, 26, 31, 32, 33]]
    for event, rows in sorted(atl.items())
    if rows
]
train = np.vstack(groups)
weights = np.concatenate([np.full(len(r), 1 / len(r)) for r in groups])
weights /= weights.mean()
print("Atlantic dev", len(groups), len(train), "Hawaii", sum(map(len, hawaii.values())))
print("columns: hold own S J K L")


def fit(width):
    features = train[:, :width]
    offset = np.average(features, axis=0, weights=weights)
    scale = np.sqrt(np.average((features - offset) ** 2, axis=0, weights=weights))
    scale[scale < 1e-8] = 1

    def design(x):
        return np.column_stack([np.ones(len(x)), (x[:, :width] - offset) / scale])

    X = design(train) * np.sqrt(weights[:, None])
    penalty = np.eye(width + 1)[1:] * np.sqrt(10)
    coef = np.linalg.lstsq(
        np.vstack([X, penalty]),
        np.r_[np.sqrt(weights) * train[:, -1], np.zeros(width)],
        rcond=None,
    )[0]
    return lambda x: design(x) @ coef


def cues(x):
    avg, diff = x[:, 12], x[:, 13]
    return np.column_stack((diff, avg + 0.5 * diff, avg - 0.5 * diff))


own = fit(8)
scene = fit(13)
cue = cues(train)
residual = train[:, -1] - scene(train)
beta = (cue.T @ (weights * residual)) / (1.05 * (cue**2).T @ weights)
print("beta J K L", *beta)
metrics = {}
for day, rows in sorted(hawaii.items()):
    test = np.array(rows)
    s = scene(test)
    pred = np.column_stack([np.zeros(len(test)), own(test), s, s[:, None] + cues(test) * beta])
    errors = pred - test[:, [-1]]
    metrics[day] = (np.mean(abs(errors), axis=0), np.mean(errors**2, axis=0))
    print(day, len(test), "mae", *metrics[day][0], "rms", *np.sqrt(metrics[day][1]))
for name, keys in [
    ("all", list(metrics)),
    ("less development", [d for d in metrics if d != "2017-07-31"]),
]:
    mae, mse = np.mean([metrics[d] for d in keys], axis=0)
    print(name, "mae", *mae, "rms", *np.sqrt(mse))
