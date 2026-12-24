"""T-2585. Do the ONECAT delays agree with a fifth channel?"""
import argparse
import gzip
import hashlib
from bisect import bisect_left, bisect_right
from collections import Counter
from itertools import combinations, permutations
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfilt

PAIRS = [(1, 0), (2, 0), (3, 0), (2, 1), (3, 1), (3, 2)]
GRID = np.arange(-2048, 2049)
BAND = butter(3, [6000, 24000], btype="bandpass", fs=384000, output="sos")


def inputs(directory):
    for line in Path(__file__).with_name("monaco-fifth.sha256").read_text().splitlines():
        digest, name = line.split()
        path = directory / name
        with path.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
                raise ValueError(f"changed data: {name}")
        yield path


def links(points, delays):
    times, values = [], []
    checked = 0
    with gzip.open(delays, "rt") as stream:
        for line in stream:
            row = line.split(",")
            if row[1].startswith("2020-01-14 "):
                h, m, s = row[1][11:].split(":")
                times.append((int(h) - 15) * 3600 + int(m) * 60 + float(s))
                values.append(tuple(map(float, row[3:9])))
                if 0 <= times[-1] < 7200 and row[-1].strip() == "True":
                    a, b, c, *rest = values[-1]
                    assert rest == [b - a, c - a, c - b]
                    checked += 1
    print("closed delay rows", checked)
    assert times == sorted(times)
    joined = []
    for line in points.read_text().splitlines():
        if line.startswith("Trajectoire_"):
            name = line[12:]
        elif ";" in line:
            t = float(line.split(";")[4]) + .58745
            i = bisect_left(times, t - .001)
            if bisect_right(times, t + .001) == i + 1:
                joined.append((t, name, i))
    uses = Counter(i for t, name, i in joined)
    return sorted((t, name, values[i]) for t, name, i in joined if uses[i] == 1)


def peak_lags(frame):
    # Cross-correlation at lag k compares x[i+k] with y[i]. Zero pad for linear lags.
    freq = np.fft.rfft(frame, n=16384, axis=0)
    lag, near = np.zeros((5, 5), int), np.zeros((5, 5), bool)
    for i, j in combinations(range(5), 2):
        v = np.abs(np.fft.irfft(freq[:, i] * freq[:, j].conj())[GRID])
        k = v.argmax()
        lag[i, j], lag[j, i] = GRID[k], -GRID[k]
        near[i, j] = near[j, i] = v[abs(GRID - GRID[k]) > 8].max() >= .95 * v[k]
    return lag, near


def measurements(data, files, later=False):
    records = []
    for num, path in enumerate(files, 6 if later else 1):
        _, _, hms, ms = path.name.split("_")
        offset = (int(hms[:2]) - 15) * 3600 + int(hms[2:4]) * 60 + int(hms[4:]) + int(ms[:3]) / 1000 + 10
        raw = np.memmap(path, mode="r", dtype="<i2", shape=(64 * 384000, 5))
        for t, name, v in data:
            if 0 <= t - offset < 60:
                i = round((t - offset + 2) * 384000)
                frame = sosfilt(BAND, raw[i - 6144:i + 3072], axis=0)[3072:]
                lag, near = peak_lags(frame)
                if later:
                    peaks = [lag[4, :4]]
                    for ms_shift in (-400, -200, -100, 100, 200, 400):
                        k = i + 384 * ms_shift
                        frame[:, 4] = sosfilt(BAND, raw[k - 6144:k + 3072, 4])[3072:]
                        peaks.append(peak_lags(frame)[0][4, :4])
                    records.append((num, name, t, v, peaks))
                else:
                    records.append((num, name, t, v, lag, near))
    return map(np.array, zip(*records))


def agreement(v, lag, channels, scale):
    actual = np.stack([lag[:, channels[i], channels[j]] for i, j in PAIRS], axis=1)
    return (abs(v * scale - actual) <= 4).sum(axis=1)


def choose(v, lag):
    results = []
    for order in permutations(range(5), 4):
        left, = set(range(5)) - set(order)
        for scale in (-8, -4, -2, -1, 1, 2, 4, 8):
            hits = agreement(v, lag, order, scale).sum()
            results.append((-int(hits), order, scale, left))
    best, order, scale, left = min(results)
    others = min(r for r in results if r[3] != left)
    gap = (others[0] - best) / v.size
    print("map (1-based)", tuple(i + 1 for i in order), "scale", scale, "remaining", left + 1,
          "hits vs rival", -best, -others[0], "/", v.size, "gap", round(gap, 5))
    return order, scale, left, gap


def neighbours(num, label, time, eligible):
    for i in np.flatnonzero(eligible):
        same = (num == num[i]) & (label != label[i]) & (abs(time - time[i]) <= 1)
        if same.any():
            yield i, min(np.flatnonzero(same), key=lambda j: (abs(time[i] - time[j]), time[j], label[j]))


def consistent(peaks, offsets):
    aligned = peaks.copy()
    aligned[..., 1:] += offsets.astype(int)
    aligned.sort(axis=-1)
    return ((aligned[..., 2:] - aligned[..., :2]) <= 8).any(axis=-1)


def compare(num, label, time, v, lag, near, details):
    train = num < 3
    order, scale, left, gap = choose(v[train], lag[train])
    passed = gap >= .1
    good = agreement(v, lag, order, scale) >= 4
    print("mapping by file", Counter(num[good].tolist()))
    for part in (train, ~train):
        print("agreement", good[part].sum(), "/", part.sum())
        passed &= good[part].mean() >= .6
    target = lag[:, left, order[0]]
    ambiguous = near[:, left, order[0]]
    x = np.column_stack((np.ones(len(v)), v[:, :3]))
    weights, _, rank, _ = np.linalg.lstsq(x[train], target[train], rcond=None)
    predicted = x @ weights
    baseline = np.median(target[train])
    print("rank", rank, "beta", weights.round(5), "median", baseline)
    print("ambiguous train/test", ambiguous[train].sum(), ambiguous[~train].sum())
    test, other = [], []
    for i, j in neighbours(num, label, time, ~train):
        test.append(i)
        other.append(j)
        if details:
            print("mark", num[i], label[i], round(time[i], 6), label[j], round(time[j], 6),
                  target[i], round(predicted[i], 5), round(predicted[j], 5), int(ambiguous[i]))
    i = np.array(test, int)
    print("opportunities", len(test), "abstentions", (~train).sum() - len(test))
    if len(test) < 60 or len(set(num[i])) < 2 or len(set(label[i])) < 3:
        print("inconclusive")
        return
    errors = abs(target[i, None] - np.column_stack((predicted[i], predicted[other],
                                                 np.full(len(i), baseline))))
    def show(title, keep):
        mae = errors[keep].mean(axis=0)
        print(title, int(keep.sum()), "MAE", mae.round(4))
        return mae
    mae = show("total", np.ones(len(i), bool))
    passed &= rank == 4 and mae[0] <= .8 * min(mae[1:])
    if not ambiguous[i].all():
        show("clear peak", ~ambiguous[i])
    for key in (num[i], label[i]):
        for group in np.unique(key):
            show(str(group), key == group)
            check = show(f"without {group}", key != group)
            passed &= check[0] < min(check[1:])
    diff = errors[:, 0] - errors[:, 1]
    print("wins losses ties", (diff < 0).sum(), (diff > 0).sum(), (diff == 0).sum())
    print("worst row (1-based)", diff.argmax() + 1, "loss", round(diff.max(), 4))
    print("passed" if passed else "failed")

    # Post-score diagnostic. Put four peaks on the reference of the first channel.
    peaks = lag[i, left][:, order]
    offsets = scale * v[:, :3]
    hits = np.column_stack([consistent(peaks, corr) for corr in
                            (offsets[i], offsets[other], np.zeros_like(offsets[i]))])
    for label_set in (np.ones(len(i), bool), good[i]):
        for f in [None, *np.unique(num[i])]:
            keep = label_set if f is None else label_set & (num[i] == f)
            print("coherence", f or "all", keep.sum(), hits[keep].sum(axis=0))


def displaced(num, label, time, v, peaks, details):
    pairs = list(neighbours(num, label, time, num >= 6))
    print("later linked", len(num), "comparisons", len(pairs))
    if not pairs:
        print("inconclusive")
        return
    i, j = np.array(pairs).T
    aligned = consistent(peaks, v[:, None, :3] * 4)
    wrong = consistent(peaks[i, 0], v[j, :3] * 4)
    zero = consistent(peaks[i, 0], np.zeros((len(i), 3)))
    hits = np.column_stack((aligned[i], wrong, zero))
    if details:
        for k, row in zip(i, hits):
            print("mark later", num[k], label[k], round(time[k], 6), *row.astype(int))
    print("native, shifts (-400,-200,-100,100,200,400), wrong, zero", hits.sum(axis=0))
    print("both marks", (aligned[i, 0] & aligned[j, 0]).sum())
    if len(i) < 100 or len(np.unique(num[i])) < 3:
        print("inconclusive")
        return
    rates = hits.mean(axis=0)
    passed = rates[0] >= .05 and rates[0] - max(rates[1:]) >= .03
    for f in np.unique(num[i]):
        included = num[i] == f
        omitted = hits[~included]
        excess = omitted[:, 0].mean() - omitted[:, 1:7].mean()
        print(f, included.sum(), hits[included].sum(axis=0), "excess without", round(excess, 5))
        passed &= excess > 0
    print("later passed" if passed else "later failed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    frame = np.zeros((6144, 5))
    frame[100 + 15 * np.arange(5), np.arange(5)] = 1
    deltas, tied = peak_lags(frame)
    assert deltas[3, 2] == 15 and deltas[1, 4] == -45 and not tied.any()
    points, events, *audio = inputs(args.directory)
    linked = links(points, events)
    print("linked", len(linked))
    rows = tuple(measurements(linked, audio[:5]))
    print("by file", Counter(rows[0].tolist()))
    compare(*rows, args.details)
    displaced(*measurements(linked, audio[5:], later=True), args.details)
