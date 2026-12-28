"""One-minute sequential S06 delay forecasts. See plan.md for the limits."""
import hashlib
import math
from pathlib import Path
import sys

import numpy as np
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, find_peaks, resample_poly, sosfiltfilt

F = 48000
REACH = 2976
FILES = [1, 5, 9, 13, 17]
MODELS = ["straight", "fixed", "offset", "updated"]


def load(data, manifest, j):
    digest, name = manifest[j-1].split()
    path = data / name
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != digest:
            raise ValueError("WAV digest")
    rate, raw = wavfile.read(path, mmap=True)
    if rate != 288000 or raw.shape != (rate*60, 5) or raw.dtype != np.int16:
        raise ValueError("WAV format")
    return raw


def band(x):
    # One channel at a time using the T-1218 filter.
    y = resample_poly(x.astype(np.float32), 1, 6)
    sos = butter(4, (2000, 20000), "bandpass", fs=F, output="sos")
    return sosfiltfilt(sos, y).astype(np.float32)


def clean(p):
    return np.minimum(p % F, F - p % F) >= 144


def peaks(ref):
    power = uniform_filter1d(ref**2, 14)
    block = F//2
    scale = np.median(power.reshape(-1, block), axis=1)
    if np.min(scale) <= 0:
        raise ValueError("median power")
    relative = power / np.interp(np.arange(len(ref)), (np.arange(len(scale))+.5)*block, scale)
    p = find_peaks(relative, height=20, distance=480)[0]
    edge = (p >= 3840) & (p <= len(ref)-3840)
    available = edge & clean(p)
    gap = np.diff(p) > 960
    isolated = available & np.r_[True, gap] & np.r_[gap, True]
    print("ch3 detected, inside edges, off pulse, isolated",
          len(p), edge.sum(), available.sum(), isolated.sum())
    return p[isolated]


def matches(ref, channel, p, name):
    delay, height = [], []
    checked = 0
    for i, at in enumerate(p):
        anchor = ref[at-40:at+120]
        near = channel[at-40-REACH:at+120+REACH]
        size = np.convolve(near**2, np.ones(len(anchor)), "valid") * (anchor**2).sum()
        r = abs(np.correlate(near, anchor, "valid")) / np.sqrt(size + 1e-9)
        j = int(r.argmax())
        if i % 80 == 0 or i == len(p)-1:
            # Explicit sliding windows in double precision.
            a = anchor.astype(float)
            w = np.lib.stride_tricks.sliding_window_view(near.astype(float), len(a))
            check = abs(np.einsum("ij,j->i", w, a)) / np.sqrt(
                np.einsum("ij,ij->i", w, w) * np.dot(a, a) + 1e-9)
            if int(check.argmax()) != j or (check.max() >= .75) != (r[j] >= .75):
                raise ValueError("independent match")
            checked += 1
        delay.append(j-REACH)
        height.append(r[j])
    delay = np.array(delay, dtype=int)
    strong = np.array(height) >= .75
    near = strong & (abs(delay) < 864)
    ok = near & clean(p+delay)
    print(name, "strong, inside radius, off pulse, independently checked",
          strong.sum(), near.sum(), ok.sum(), checked)
    return ok, delay[ok]/48


def design(x):
    return np.column_stack([x, np.sqrt(18**2-x*x), np.ones_like(x)])


def predict(history, x, label):
    fixed = np.vstack(history[:2])
    output = []
    for model in MODELS:
        data = fixed if model in ("straight", "fixed") else history[-1]
        fit = data[:, 0] < 40*F
        xt, yt = data[fit, 1:].T
        xc, yc = data[~fit, 1:].T
        if len(xt) < 20 or len(xc) < 10:
            print(label, model, "insufficient fit/calibration", len(xt), len(xc))
            return None
        if model == "straight":
            coeff = [-1., 0., 0.]
        elif model == "offset":
            coeff = [-1., 0., np.mean(xt+yt)]
        else:
            beta, _, rank, _ = np.linalg.lstsq(design(xt)[:, :2], yt, rcond=None)
            if rank != 2:
                print(label, model, "rank too low", rank)
                return None
            coeff = [*beta, 0.]
        centre = design(x) @ coeff
        residual = abs(yc - design(xc) @ coeff)
        half = np.sort(residual)[math.ceil(.9*(len(xc)+1))-1]
        if label == "recorded":
            print(model, "fit calibration a b c half-width", len(xt), len(xc),
                  *(f"{v:.6f}" for v in [*coeff, half]))
        output.append((centre-half, centre+half))
    return np.array(output)


def score(intervals, y):
    lower, upper = intervals[:, 0], intervals[:, 1]
    covered = ((lower <= y) & (y <= upper)).mean(axis=1)
    width = upper-lower
    loss = width + 20*np.maximum(0, np.maximum(lower-y, y-upper))
    independent = []
    for lo, hi in intervals:
        values = []
        for left, right, truth in zip(lo, hi, y):
            miss = left-truth if truth < left else truth-right if truth > right else 0.
            values.append(right-left + 20*miss)
        independent.append(math.fsum(values)/len(values))
    np.testing.assert_allclose(loss.mean(1), independent, atol=1e-10, rtol=0)
    return np.column_stack([covered, width.mean(1), loss.mean(1)])


def synthetic(x, theta):
    q = np.deg2rad(theta)
    arrival = -18*np.cos(np.arccos(x/18)+q)
    other = design(x)[:, :2] @ [-math.cos(q), math.sin(q)]
    np.testing.assert_allclose(arrival, other, atol=1e-8, rtol=0)
    if theta == 0:
        np.testing.assert_allclose(arrival, -x, atol=1e-8, rtol=0)
    return arrival


def report(task, minute, stats):
    print(task, minute, " | ".join(" ".join(f"{v:.6f}" for v in row) for row in stats))


def main(data, root):
    manifest = (root/"experiments/vertical.sha256").read_text().splitlines()
    histories = {k: [] for k in ["recorded", "synthetic-zero", "synthetic-turn"]}
    results = {k: [] for k in [*histories, "shift+12"]}
    print("coverage, width ms, score ms in order", *MODELS)
    enough = True
    for index, j in enumerate(FILES):
        print("file", j)
        raw = load(data, manifest, j)
        ref = band(raw[:, 2])
        peaks3 = peaks(ref)
        good, x = matches(ref, band(raw[:, 4]), peaks3, "ch5")
        p = peaks3[good]
        if index >= 2:
            # Compute and store every forecast before extracting channel 4.
            fixed = {k: predict(history, x, k) for k, history in histories.items()}
            print("locked", len(p), "queries")
        ok, y = matches(ref, band(raw[:, 3]), p, "ch4")
        print("nonconstant channels", [c+1 for c in range(5)
                                       if raw[:, c].min() != raw[:, c].max()])
        del raw, ref
        print("matched, missing, below 40s, remaining",
              len(y), len(p)-len(y), (p[ok] < 40*F).sum(), (p[ok] >= 40*F).sum())
        values = {"recorded": y, "synthetic-zero": synthetic(x[ok], 0),
                  "synthetic-turn": synthetic(x[ok], 10*index)}
        if index >= 2:
            enough &= len(y) >= 10 and all(v is not None for v in fixed.values())
            for key in results:
                mode = "recorded" if key == "shift+12" else key
                if not len(y) or fixed[mode] is None:
                    continue
                target = y+12 if key == "shift+12" else values[key]
                row = score(fixed[mode][:, :, ok], target)
                results[key].append(row)
                report(key, j, row)
        for mode, target in values.items():
            histories[mode].append(np.column_stack([p[ok], x[ok], target]))
    print("support", "sufficient" if enough else "insufficient")
    for task, rows in results.items():
        if len(rows) == 3:
            report(task, "mean", np.mean(rows, axis=0))
            for i, j in enumerate(FILES[2:]):
                report(task, "omit-"+str(j), np.delete(rows, i, axis=0).mean(0))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
