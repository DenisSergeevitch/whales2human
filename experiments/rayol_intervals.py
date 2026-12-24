"""T-2600. Does ranking two spacings predict support on other channels?"""
import argparse
from collections import Counter, defaultdict
import hashlib
from pathlib import Path
import struct
import tarfile

import numpy as np
from scipy.signal import butter, sosfilt

FS, N, HALF = 128000, 23016960, 3200
CENTERS = (0, -32000, 32000)
TABLE = "UTC_V12.log_voie0_IPI.txt"
FILT = butter(4, [2500, 18000], btype="bandpass", fs=FS, output="sos")


def files(folder):
    pins = Path(__file__).with_name("rayol-intervals.sha256").read_text("ascii")
    paths = []
    for line in pins.splitlines():
        digest, relative = line.split()
        p = folder / Path(relative).name
        with p.open("rb") as handle:
            if hashlib.file_digest(handle, "sha256").hexdigest() != digest:
                raise ValueError(f"Unexpected hash for {p.name}")
        paths.append(p)
    archive, *march4 = paths
    names = {p.name[:15]: p for p in march4}
    with tarfile.open(archive, "r:") as tar:
        def get(name):
            info = tar.getmember(name)
            if not info.isreg() or info.size > 44 + 10 * N:
                raise ValueError(name)
            with tar.extractfile(info) as f:
                return f.read()

        for stem in ("20220304_160017", "20220306_073737", "20220304_160329", "20220304_165758"):
            rows = get(stem + TABLE)
            data = (get("WAVSAMPLE/" + stem + "UTC_V12.log.wav")
                    if stem.startswith("20220306") else names[stem].read_bytes())
            header = struct.unpack("<4sI4s4sIHHIIHH4sI", data[:44])
            if len(data) != 44 + 10 * N or header != (
                b"RIFF", 36 + 10 * N, b"WAVE", b"fmt ", 16, 1, 5, FS, 10 * FS,
                10, 16, b"data", 10 * N
            ):
                raise ValueError(f"Unexpected PCM in {stem}")
            yield stem, rows, np.frombuffer(data, "<i2", offset=44).reshape(N, 5)


def eligible(rows, raw):
    marks = defaultdict(list)
    for row in rows.splitlines():
        t, d, score = map(float, row.split())
        if not np.isfinite([t, d, score]).all() or t < 0:
            raise ValueError("Invalid table")
        frame, lag = round(t * FS), round(d * FS)
        if max(abs(t * FS - frame), abs(d * FS - lag)) > 1e-6:
            raise ValueError("Not sample aligned")
        marks[frame].append((score, lag))
    counts, kept = Counter(), []
    for t, choices in sorted(marks.items()):
        if len(choices) != 2:
            counts["multiplicity"] += 1
            continue
        (s, low), (u, high) = sorted(choices)
        if s == u or min(low, high) < 128 or max(low, high) > 2560 or abs(high - low) < 32:
            counts["lags_or_tie"] += 1
        elif t < 35200 or t + 35200 > len(raw):
            counts["edge"] += 1
        elif any(abs(raw[t + c - HALF:t + c + HALF].astype(np.int32)).max() >= 32767
                 for c in CENTERS):
            counts["clip"] += 1
        else:
            kept.append((t, high, low))
    print("rows times kept", sum(map(len, marks.values())), len(marks), len(kept), dict(counts))
    return kept


def strength(window, lag):
    best = 0.
    for k in range(lag - 2, lag + 3):
        a, b = window[:-k], window[k:]
        norm = np.sqrt((a @ a) * (b @ b))
        if norm:
            best = max(best, abs(a @ b) / norm)
    return best


def measure(raw, ticks):
    out = np.empty((len(ticks), 5, 2, 3))
    for j in range(5):
        x = sosfilt(FILT, raw[:, j].astype(float))
        for i, (t, high, low) in enumerate(ticks):
            for k, off in enumerate(CENTERS):
                w = x[t + off - HALF:t + off + HALF]
                out[i, j, 0, k] = strength(w, high)
                out[i, j, 1, k] = strength(w, low)
    return out

def summary(name, values):
    if not len(values):
        print(name, 0)
        return np.nan
    matched = values[:, :, 0]
    moved = values[:, :, 1:].mean(axis=2)
    excess = matched - moved
    difference = (excess[:, 0] - excess[:, 1]).mean()
    print(name, len(values), *(f"{v:.8f}" for group in (matched, moved, excess)
                                for v in group.mean(axis=0)), f"{difference:.8f}")
    return difference


def analyze(stem, rows, raw, details):
    print(stem, flush=True)
    ticks = eligible(rows, raw)
    if not ticks:
        return False, np.nan, np.nan, False
    x = measure(raw, ticks)
    held = x[:, 1:].mean(axis=1)
    margins = held[:, :, 0] - held[:, :, 1:].mean(axis=2)
    delta = margins[:, 0] - margins[:, 1]
    masks = np.array([t // (30 * FS) for t, _, _ in ticks])
    if details:
        for item, score in zip(ticks, delta):
            print("row", *item, f"{score:.12f}")
    contrast = summary("other_four", held)
    print("wins ties losses", sum(delta > 0), sum(delta == 0), sum(delta < 0))
    i = int(delta.argmin())
    print("smallest H minus L", *ticks[i], f"{delta[i]:.8f}")
    guards = []
    for j in range(5):
        summary(f"ch{j}", x[:, j])
        if j:
            guards.append(summary(f"omit_ch{j}", np.delete(x[:, 1:], j - 1, 1).mean(axis=1)))
    for k in range(6):
        summary(f"block{k}", held[masks == k])
        guards.append(summary(f"omit_block{k}", held[masks != k]))
    ref = x[:, 0, 0]
    enough = len(ticks) >= 200 and len(set(masks)) >= 4
    reference = ref[:, 0].mean() - ref[:, 1:].mean()
    stable = margins[:, 0].mean() >= .01 and min(guards) > 0
    return enough, reference, contrast, stable


def followup(stem, rows, raw):
    print("follow-up", stem, flush=True)
    ticks = eligible(rows, raw)
    n = len(ticks)
    blocks = np.array([t // (30 * FS) for t, _, _ in ticks])
    other = {}
    for block in range(6):
        indices = np.flatnonzero(blocks == block)
        if len(indices) > 1:
            other.update(zip(indices, np.roll(indices, -(len(indices) // 2))))
    if n < 200 or len(other) < 200:
        print("insufficient coverage")
        return

    wins, gaps = [], []
    for j in range(5):
        x = sosfilt(FILT, raw[:, j].astype(float))
        energy, diffs = [], []
        for i, (t, h, l) in enumerate(ticks):
            a, b, c = [np.mean(x[t + d - 384:t + d + 384] ** 2) for d in CENTERS]
            energy.append(.5 + .5 * np.sign(a - (b + c) / 2))
            if i in other:
                _, u, v = ticks[other[i]]
                w = x[t - HALF:t + HALF]
                diffs.append((strength(w, h) + strength(w, l) -
                              strength(w, u) - strength(w, v)) / 2)
        wins.append(np.mean(energy))
        gaps.append(np.mean(diffs))
        print(f"ch{j}", n, f"{wins[j]:.8f}", len(other), f"{gaps[j]:.8f}")
    rate = np.mean(wins[1:])
    gap = np.mean(gaps[1:])
    print("energy", f"{rate:.8f}", "pass" if rate >= .60 and min(wins[1:]) > .5 else "fail")
    print("spacing", f"{gap:.8f}", "pass" if gap >= .005 and min(gaps[1:]) > 0 else "fail")


def check():
    w = np.zeros(6400)
    w[2000] = w[2640] = 1
    assert strength(w, 638) == .5
    assert strength(w, 637) == 0
    assert strength(w * 0, 640) == 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    check()
    records = files(args.folder)
    dev, test = [analyze(*next(records), args.details) for _ in range(2)]
    if not (dev[0] and test[0] and dev[1] > 0 and test[1] > 0):
        print("inconclusive")
    elif dev[2] > 0 and test[2] >= .01 and test[3]:
        print("candidate measurement only")
    else:
        print("failed")
    for record in records:
        followup(*record)


if __name__ == "__main__":
    main()
