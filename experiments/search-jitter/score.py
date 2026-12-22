import csv
import hashlib
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.io import loadmat

ROOT = Path(sys.argv[1]).resolve()
if ROOT.is_relative_to(Path(__file__).resolve().parents[2]):
    raise ValueError("Use an external data folder")
PAIRS = [
    ("14_119", "ab", 1870.17),
    ("15_061", "bc", 3833.84),
    ("15_078", "ac", 2466.84),
    ("15_090", "ab", 1449.72),
    ("15_091", "ab", 2011.47),
]
LIMIT = {"119a": 33440, "119b": 31590, "061b": 26800, "078a": 35570, "090b": 32455}
US = 1000000


def inputs():
    data = {}
    for line in Path(__file__).with_name("files.sha256").read_text().splitlines():
        pin, name = line.split()
        path = ROOT / name
        with path.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != pin:
                raise ValueError(name)
        if name.endswith(".mat"):
            obj = loadmat(path, squeeze_me=True, variable_names=["fs", "p", "pitch"])
            assert obj["fs"] == 10
            tag = path.stem[:9]
            x = np.array([obj[k] for k in ("p", "pitch")], dtype=float)
            data[tag] = x[:, : 10 * LIMIT.get(tag[-4:], x.shape[1])]
            assert np.isfinite(data[tag]).all()
    marks = {f'"{tag}"'.encode(): [] for tag in data}
    with (ROOT / "clall.txt").open("rb") as f:
        next(f)
        for n, line in enumerate(f, 2):
            _, t, tag, depth = line.split()
            if tag in marks:
                marks[tag].append((float(t), n, float(depth)))
    result = {}
    for tag, x in data.items():
        t, lines, z = np.array(sorted(marks[f'"{tag}"'.encode()])).T
        us = np.rint(t * US).astype(int)
        assert np.all(np.diff(us) > 0)
        pos = us // 100000
        ok = (pos >= 0) & (pos < x.shape[1]) & np.isfinite(z)
        err = np.median(abs(x[0, pos[ok]] - z[ok]))
        assert err <= 2
        print(tag, len(t), ok.sum(), round(err, 4))
        result[tag] = x, us, lines.astype(int)
    return result


def shared(a, b, tolerance):
    ends = []
    gaps = np.diff(b)
    left = b.searchsorted(a[:-4] - 3 * US)
    right = b.searchsorted(a[:-4] + 3 * US, "right").clip(max=len(b) - 4)
    windows = np.lib.stride_tricks.sliding_window_view(gaps, 4)
    for i, ga in enumerate(np.lib.stride_tricks.sliding_window_view(np.diff(a), 4)):
        if left[i] >= right[i]:
            continue
        match = np.all(abs(windows[left[i] : right[i]] - ga) <= tolerance, axis=1)
        for j in np.flatnonzero(match) + left[i]:
            ends.append(max(a[i + 4], b[j + 4]))
    return np.unique(ends)


def train(times, end, tight):
    lo, hi = times.searchsorted([end - 10 * US, end], "right")
    if hi - lo < 7:
        return "sparse"
    marks = times[lo:hi]
    gaps = np.diff(marks)
    if gaps.min() < (350000 if tight else 280000):
        return "short"
    if gaps.max() > (1200000 if tight else 1500000):
        return "long"
    if max(end - marks[-1], marks[0] - end + 10 * US) > 1500000:
        return "edge"
    pace = np.median(gaps)
    jitter = np.log1p(100 * np.median(abs(np.diff(gaps))) / pace)
    return jitter, pace / US, len(marks), gaps[-1] / US


def sample(data, pair, shift=0, tight=False, tolerance=3000, verbose=False):
    day, suffix, offset = pair
    clocks = np.array([0, round((offset + shift) * US)])
    sensors, marks, lines = zip(*(data["sw" + day + s] for s in suffix))
    times = [m + c for m, c in zip(marks, clocks)]
    ends = [c + x.shape[1] * 100000 for c, x in zip(clocks, sensors)]
    echoes = shared(*times, tolerance)
    counts = Counter()
    rows = []
    for t in range(
        (clocks[1] + 10 * US - 1) // (10 * US) * 10 * US, min(ends), 10 * US
    ):
        if t - clocks[1] < 25 * US:
            counts["history"] += 2
            continue
        if echoes.searchsorted(t, "right") > echoes.searchsorted(t - 40 * US, "right"):
            counts["shared"] += 2
            continue
        motion = []
        for x, i in zip(sensors, (t - clocks) // 100000):
            motion.append((x[0, i], x[0, i] - x[0, i - 100], np.degrees(x[1, i])))
        if any(z < 50 or abs(p) > 45 for z, _, p in motion):
            counts["posture"] += 2
            continue
        for a, b in [(0, 1), (1, 0)]:
            old, new, prev, now = bins = [
                train(times[k], t - d * US, tight)
                for k, d in [(a, 15), (a, 5), (b, 10), (b, 0)]
            ]
            bad = next((x for x in bins if isinstance(x, str)), None)
            if bad:
                counts["past_" + bad] += 1
                continue
            cue = int(new[0] - old[0] >= 0.4)
            counts["issued" + str(cue)] += 1
            if t + 10 * US >= ends[b]:
                counts["missing"] += 1
                continue
            target = train(times[b], t + 10 * US, tight)
            if isinstance(target, str):
                counts["future_" + target + str(cue)] += 1
                continue
            late = [train(times[a], t + d * US, tight) for d in [20, 30]]
            placebo = -1
            if t + 30 * US < ends[a] and all(isinstance(x, tuple) for x in late):
                placebo = int(late[1][0] - late[0][0] >= 0.4)
            features = (
                *prev,
                *now,
                *motion[b],
                *old,
                *new[1:],
                *motion[a],
                abs(motion[a][0] - motion[b][0]),
                abs(now[1] - new[1]),
            )
            loc = [
                lines[k][times[k].searchsorted(t + d * US, "right") - 1]
                for k, d in [(a, -5), (b, 0), (b, 10)]
            ]
            counts["scores"] += 1
            counts["target_marks"] += target[2]
            rows.append(
                [
                    int(day[-3:]),
                    a,
                    t // US,
                    *loc,
                    new[0],
                    placebo,
                    cue,
                    target[0],
                    *features,
                ]
            )
    if verbose:
        print(day, dict(counts))
    return np.array(rows)


def ridge(x, y, test):
    center = x.mean(0)
    scale = x.std(0)
    scale[scale == 0] = 1
    z = (x - center) / scale
    beta = np.linalg.solve(z.T @ z + 10 * np.eye(z.shape[1]), z.T @ (y - y.mean(0)))
    return y.mean(0) + (test - center) / scale @ beta


def evaluate(parts, label, placebo=False):
    rows = np.vstack(parts)
    if placebo:
        rows[:, 8] = rows[:, 7]
    day, direction = rows[:, :2].T
    cue, y = rows[:, 8:10].T
    x = rows[:, 10:]
    predictions = np.empty((len(rows), 3))
    dates = [119, 61, 78, 90, 91]
    losses = []
    for date in dates:
        test = day == date
        train_set = ~test & (day != 91)
        base = ridge(x[train_set, :11], y[train_set], x[test, :11])
        shared_fit, q = ridge(x[train_set], rows[train_set, 8:10][:, ::-1], x[test]).T
        predictions[test] = np.column_stack((base, shared_fit, q.clip(0, 1)))
        updated = shared_fit + 0.1 * (cue[test] - q.clip(0, 1))
        mse = (
            (np.column_stack((base, shared_fit, updated)) - y[test, None]) ** 2
        ).mean(0)
        losses.append(mse)
        if label == "main":
            print(date, len(base), int(cue[test].sum()), mse, mse[1] - mse[2])
    avg = np.mean(losses[:4], axis=0)
    print(
        label,
        len(rows),
        avg,
        "gain",
        round(avg[1] - avg[2], 8),
        "April",
        round(mse[1] - mse[2], 8),
    )
    if label != "main":
        return
    base, baseline, q = predictions.T
    updated = baseline + 0.1 * (cue - q)
    with (ROOT / "jitter.csv").open("w") as out:
        writer = csv.writer(out)
        writer.writerow(
            "day A_index second A_line B_line end_line A_J late high Y B shared updated error_B error_shared error_updated".split()
        )
        writer.writerows(
            np.column_stack(
                (
                    rows[:, :10],
                    base,
                    baseline,
                    updated,
                    y - base,
                    y - baseline,
                    y - updated,
                )
            )
        )
    gains = np.array(losses[:4])[:, 1] - np.array(losses[:4])[:, 2]
    boot = gains[np.indices((4,) * 4)].mean(0)
    print(
        "bootstrap",
        np.quantile(boot, [0.025, 0.975]),
        "omit",
        (gains.sum() - gains) / 3,
    )
    rng = np.random.default_rng(568)
    null = np.zeros(999)
    for date in dates[:4]:
        for a in (0, 1):
            idx = (day == date) & (direction == a)
            residual = y[idx] - baseline[idx]
            shifts = rng.integers(1, idx.sum(), size=999)
            rotated = np.array([np.roll(cue[idx], s) for s in shifts])
            null += (residual**2 - (residual - 0.1 * (rotated - q[idx])) ** 2).sum(
                1
            ) / (4 * (day == date).sum())
    print(
        "rotations >= observed",
        sum(null >= gains.mean()),
        "95%",
        np.quantile(null, 0.95),
    )


data = inputs()
parts = [sample(data, p, verbose=True) for p in PAIRS]
evaluate(parts, "main")
evaluate([r[r[:, 14] <= r[:, 10]] for r in parts], "B flat or falling")
common = [r[r[:, 7] >= 0] for r in parts]
evaluate(common, "common")
evaluate(common, "future A", True)
for shift in (-11.27, 11.27):
    evaluate(parts[:4] + [sample(data, PAIRS[4], shift)], str(shift))
for options in [dict(shift=-1), dict(shift=1), dict(tight=True), dict(tolerance=10000)]:
    evaluate([sample(data, p, **options) for p in PAIRS], str(options))
