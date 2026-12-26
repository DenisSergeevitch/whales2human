"""Second nominal reconstruction from the same verified pressure and mark arrays."""

import csv
import sys
from pathlib import Path

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import inputs


def starts(times, companions):
    def train(x):
        return len(x) >= 11 and np.min(x[10:] - x[:-10]) <= 30

    if not train(times):
        return False, False
    keep = np.ones(len(times), bool)
    for a in companions:
        nearby = a[(a >= times[0] - 15) & (a < times[-1] + 46)]
        if len(nearby) < 4:
            continue
        quads = sliding_window_view(nearby, 4)
        for i, b in enumerate(sliding_window_view(times, 4)):
            delta = quads[:, 0] - b[0]
            options = quads[(delta >= -15) & (delta < 15)]
            if np.any(np.max(abs(np.diff(options) - np.diff(b)), axis=1) < 0.003):
                keep[i : i + 4] = False
    return True, train(times[keep])


def recount(days):
    for date, tracks in days.items():
        marks = {name: np.array(track.marks) + track.offset for name, track in tracks.items()}
        for name, b in tracks.items():
            p = b.depth
            # A fresh passage requires a shallow observation after both the last
            # deep sample and the last pressure break.
            idx = np.arange(len(p))
            last_reset = np.maximum.accumulate(np.where((p >= 50) | ~np.isfinite(p), idx, -1))
            last_shallow = np.maximum.accumulate(np.where(p <= 10, idx, -1))
            for t in np.flatnonzero((p >= 50) & (idx >= 130)):
                if last_shallow[t] <= last_reset[t - 1] or not np.isfinite(p[t - 130 : t + 1]).all():
                    continue
                now = t + b.offset
                dt = marks[name] - now
                if p[t] <= p[t - 30] or np.any((dt >= -130) & (dt < 0)) or t + 180 >= len(p):
                    continue
                depths = {}
                for other, a in tracks.items():
                    end = now - a.offset - 10
                    if other != name and end >= 120 and end < len(a.depth):
                        segment = a.depth[end - 120 : end + 1]
                        if np.isfinite(segment).all():
                            depths[other] = segment
                if not depths:
                    continue
                chosen = max(sorted(depths), key=lambda k: depths[k][-1])
                z = depths[chosen]
                older, recent = np.histogram(
                    marks[chosen][marks[chosen] < now - 10], [now - 130, now - 70, now - 10]
                )[0]
                if recent and recent < 20:
                    continue
                base = [p[t], p[t] - p[t - 30], p[t - 10] - p[t - 70], z[-1], z[-1] - z[-61], z[-1] > 50]
                labels = starts(
                    marks[name][(dt >= 0) & (dt < 180)], [v for k, v in marks.items() if k != name]
                )
                group = "2015-03-31" if date == "2015-04-01" else date
                yield group, (name, int(t)), chosen, base + [recent >= 20, older >= 20], labels


def check(data, private):
    days, keys, choices, design, labels = zip(*recount(inputs(data)))
    x, y = np.array(design, float), np.array(labels, float)
    days = np.array(days)
    pred = np.empty((len(x), 2, 3))
    losses = []
    print("depth x activity [shallow zero, shallow active, deep zero, deep active], older differs")
    for group in [*np.unique(days), "all"]:
        test = (days == group) if group != "all" else np.ones(len(x), bool)
        arms = np.bincount((2 * x[test, 5] + x[test, 6]).astype(int), minlength=4)
        print(group, arms, sum(x[test, 6] != x[test, 7]))
        if group == "all":
            break
        for model, extra in enumerate([[], [6], [7]]):
            a = x[:, list(range(6)) + extra]
            center = np.average(a[~test], axis=0)
            scale = np.sqrt(np.mean((a[~test] - center) ** 2, axis=0))
            scale[scale == 0] = 1
            matrix = np.column_stack((np.ones(len(x)), (a - center) / scale))
            penalty = np.eye(matrix.shape[1])[1:] * np.sqrt(10)
            weights = np.linalg.lstsq(
                np.vstack((matrix[~test], penalty)),
                np.vstack((y[~test], np.zeros((len(penalty), 2)))),
                rcond=None,
            )[0]
            pred[test, :, model] = (matrix[test] @ weights).clip(0, 1)
        losses.append(((pred[test] - y[test, :, None]) ** 2).mean(axis=0))
    with private.open() as f:
        seen = set()
        for row in csv.reader(f):
            label, tag, t, other, active, older, hit, *scores = row
            i, j = keys.index((tag, int(t))), int(label)
            assert choices[i] == other and (i, j) not in seen
            assert [active, older] == [str(bool(v)) for v in x[i, -2:]]
            assert y[i, j] == float(hit)
            expected = np.r_[pred[i, j], (pred[i, j] - y[i, j]) ** 2]
            np.testing.assert_allclose(expected, np.array(scores, float), atol=1e-10, rtol=0)
            seen.add((i, j))
        assert len(seen) == len(keys) * 2
    print(len(keys), "rows verified, means raw/deleted", np.mean(losses, axis=0).round(8))


if __name__ == "__main__":
    check(*map(Path, sys.argv[1:]))
