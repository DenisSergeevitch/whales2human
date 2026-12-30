"""Re-pick peaks, use augmented least squares, and check that test audio cannot affect training."""

import csv
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pathfit as p


def center(z, t, r, w):
    a = z[t - r - w // 2 : t + r + w // 2 + 1]
    return int(t - r + np.argmax(np.var(sliding_window_view(a, w), axis=1)))


def scan(z, marks, w):
    early = np.array([center(z, t, 90, w) for t in marks])
    delay = [center(z, t + 3150, 240, w) - t for t in early[:4]]
    M = np.c_[np.ones(7), early - early[1]]
    forecast = M @ np.linalg.lstsq(M[1:4], delay[1:4], rcond=None)[0]
    for j in (4, 5, 6):
        delay.append(center(z, early[j] + round(forecast[j]), 90, w) - early[j])
    return early, np.array(delay)


def solve(x, target):
    n = x.shape[1]
    damp = np.sqrt(0.1 * (x * x).sum() / n)
    return np.linalg.lstsq(
        np.vstack([x, damp * np.eye(n)]), np.r_[target, np.zeros(n)], rcond=None
    )[0]


def fit(z, t, d):
    src, late = [], []
    for early, lag in zip(t[1:], d[1:]):
        cols = np.stack(
            [z[early - 90 - k : early + 91 - k] for k in range(-30, 31)], axis=1
        )
        cols -= cols.mean(0)
        src.append(cols / np.linalg.norm(cols[:, 30]))
        windows = np.stack(
            [z[early + lag - 90 + k : early + lag + 91 + k] for k in range(-30, 31)]
        )
        windows -= windows.mean(1, keepdims=True)
        late.append(windows / np.linalg.norm(windows, axis=1, keepdims=True))

    def scores(h):
        aligned, values = [], []
        for x, y in zip(src[:3], late[:3]):
            pred = x @ h
            r = y @ pred / np.linalg.norm(pred)
            i = np.argmax(abs(r))
            aligned.append(y[i] * np.sign(r[i]))
            values.append(abs(r[i]))
        return np.concatenate(aligned), np.mean(values)

    candidates = []
    for initial in [np.eye(61)[30]] + [
        solve(x, y[30]) for x, y in zip(src[:3], late[:3])
    ]:
        h = initial
        for _ in range(8):
            h = solve(np.vstack(src[:3]), scores(h)[0])
        candidates.append(h)
    h = max(candidates, key=lambda x: scores(x)[1])
    held = np.array([x @ h for x in src[3:]])
    held /= np.linalg.norm(held, axis=1, keepdims=True)
    return h, np.stack([abs(y @ held.T).max(0) for y in late[3:]])


def bound(x, y):
    return min(
        np.ptp(y - x * ((y[j] - y[i]) / (x[j] - x[i]))) / 2
        for i, j in combinations(range(len(x)), 2)
    )


def main(folder, dest):
    with (dest / "matrix.tsv").open() as f:
        scores = list(csv.DictReader(f, delimiter="\t"))
    with (dest / "delay-summary.tsv").open() as f:
        original = list(csv.DictReader(f, delimiter="\t"))
    times = {}
    for dev, marks, z in p.read(folder):
        z = z.astype(float)
        for width in (21, 43, 121):
            times[dev, width] = scan(z, marks, width)
        t, d = times[dev, 43]
        h, s = fit(z, t, d)
        wanted = np.array(
            [
                float(r["filtered"])
                for r in scores
                if r["mode"] == "primary" and r["device"] == dev
            ]
        ).reshape(3, 3)
        assert np.allclose(s, wanted, atol=5.1e-8, rtol=0)
        # Re-read training only. Nothing after the final training buffer is available.
        prefix = z[: t[3] + 3751]
        a = p.early(prefix, marks[:4])
        y = p.extract(prefix, a + 3150, 600)
        offsets, _, _ = p.locate(a, y, p.PRIMARY)
        x, y = p.frames(p.extract(prefix, a, 150), y, offsets)
        hp = p.fit(x[1:], y[1:])[0]
        assert np.allclose(h, hp, atol=1e-9, rtol=0)
        print(dev, "independent matrix, coefficients and prefix agree")
    comparison = []
    for row in original:
        w, start = int(row["width"]), int(row["first"]) - 1
        trains, delays = [], []
        for dev, key in zip(p.DEV, ["erase_a", "erase_b"]):
            t, d = times[dev, w]
            x, y = t[start:] - t[start], d[start:]
            assert abs(bound(x, y) / 2 - float(row[key])) < 1e-6
            trains.append(x)
            delays.append(y)
        shared = bound(np.mean(trains, axis=0), delays[0] - delays[1]) / 4
        comparison.append(
            {
                "width": w,
                "first": start + 1,
                "shared_separate": row["shared"],
                "shared_one_axis": round(float(shared), 6),
            }
        )
    p.table(dest / "reference.tsv", comparison)
    for dev in p.DEV:
        shifts = np.ptp([times[dev, w][1] for w in (21, 43, 121)], axis=0)
        print(dev, "delay ranges across widths, ticks", shifts.tolist())


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
