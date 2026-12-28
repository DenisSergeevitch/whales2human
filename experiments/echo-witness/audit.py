"""Rebuild the S06 field marks and matched digital controls of #3726."""

import csv
import hashlib
from collections import Counter
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import wavfile

HERE = Path(__file__).resolve().parent
FILTER = signal.butter(4, [3000, 19500], fs=48000, btype="bandpass", output="sos")
W = 48  # samples per ms


def filtered(x):
    return signal.sosfilt(FILTER, signal.resample_poly(x, 1, 6))


def read(folder, file):
    digest, name = (
        (HERE.parent / "vertical.sha256").read_text().splitlines()[file - 1].split()
    )
    path = folder / name
    with path.open("rb") as stream:
        assert hashlib.file_digest(stream, "sha256").hexdigest() == digest
    rate, raw = wavfile.read(path, mmap=True)
    assert rate == 288000 and raw.dtype == np.int16 and raw.shape == (60 * rate, 5)
    return raw


def templates(raw, file):
    table = HERE.parent / "multi-scene" / "selection.csv"
    assert hashlib.sha256(table.read_bytes()).hexdigest() == (
        "5f6fbf5fc7fe86224d8e79feb186ebf2be6c06ff1cef0c9f5d0e7f37fe7ea290"
    )
    with table.open() as stream:
        for row in csv.DictReader(stream):
            if int(row["file"]) == file:
                k = int(row["block"]) * 2880000 + int(row["sample"])
                x = filtered(np.pad(raw[k - 160 : k + 310, 2] * np.hanning(470), 600))
                peak = np.argmax(abs(x))
                yield x[peak - 48 : peak + 48] / abs(x[peak])


def cut(x, k):
    return x[k - 38 : k + 38]


def pick(ref, x, k, radius):
    segment = x[k - radius - 38 : k + radius + 38]
    e = np.r_[0.0, np.cumsum(segment**2)]
    norm = np.sqrt(np.maximum(1e-24, e[76:] - e[:-76]))
    ratio = norm / max(np.linalg.norm(ref), 1e-12)
    cosine = abs(np.correlate(segment, ref)) / norm / max(np.linalg.norm(ref), 1e-12)
    objective = cosine * np.minimum(ratio, 1.25) ** 0.45
    j = np.argmax(objective)
    rivals = np.flatnonzero(objective >= objective[j] * 0.95)
    return int(j - radius), cosine[j], bool(np.any(abs(rivals - j) >= 4 * W))


def detect(y):
    blocks = abs(y[0, : y.shape[1] // 24 * 24].reshape(-1, 24))
    peaks = blocks.max(axis=1)
    ids = np.flatnonzero((peaks[1:-1] > peaks[:-2]) & (peaks[1:-1] >= peaks[2:])) + 1
    # Compute rolling floors only at possible peaks.
    ids = ids[ids >= 220]
    floors = np.median(
        np.lib.stride_tricks.sliding_window_view(peaks, 200)[ids - 200], axis=1
    )
    last = -4 * W
    marks = []
    for i in ids[peaks[ids] >= 6 * np.maximum(floors, 1e-8)]:
        k = int(i * 24 + blocks[i].argmax())
        if k < last + 4 * W or k > y.shape[1] - 60 * W:
            continue
        last = k
        matches = [pick(cut(y[0], k), x, k, 17 * W) for x in y[1:3]]
        if min(q for _, q, _ in matches) >= 0.65:
            marks.append((k, matches[0][0], matches[1][0]))
    return marks


def similarity(x, a, b):
    ref = cut(x, a)
    return max(
        abs(ref @ cut(x, b + j))
        / (max(np.linalg.norm(ref), 1e-12) * max(np.linalg.norm(cut(x, b + j)), 1e-12))
        for j in range(-6, 7)
    )


def audit(y, a, b, raw=None):
    row = {"a": a[0], "b": b[0], "a5": a[1], "a4": a[2], "b5": b[1], "b4": b[2]}
    h = [pick(cut(y[0], t), y[3], t, 52 * W) for t in (a[0], b[0])]
    u, v = a[0] + h[0][0], b[0] + h[1][0]
    row.update(
        a1=h[0][0],
        b1=h[1][0],
        quality=min(x[1] for x in h),
        rival=int(any(x[2] for x in h)),
    )
    if raw is not None:
        row["clip"] = int(
            any(
                np.any((s == -32768) | (s == 32767))
                for k, c in [(a[0], 2), (b[0], 2), (u, 0), (v, 0)]
                for s in [raw[k * 6 - 288 : k * 6 + 289, c]]
            )
        )
    if row["quality"] < 0.65 or abs(v - u) < 4 * W:
        return dict(row, status="weak" if row["quality"] < 0.65 else "collision")
    gap = b[0] - a[0]
    change = np.array([b[1] - a[1], b[2] - a[2], h[1][0] - h[0][0]])
    g = any(
        np.all(
            abs(change - np.array([-1, 1, -3]) * gap * 25 / d)
            <= np.array([6, 6, 18]) * W
        )
        for d in (90, -170)
    )
    w = similarity(y[3], u, v)
    r = similarity(y[0], a[0], b[0])
    return dict(
        row,
        status="ok",
        shortest=int(min(gap, min(change + gap))),
        hidden=w,
        reference=r,
        G=int(g),
        W=int(g and w >= 0.8),
        R=int(g and r >= 0.8),
    )


def different(a, b):
    return max(abs(a[1] - b[1]), abs(a[2] - b[2])) >= W


def field(y, raw, file):
    marks = detect(y)
    counts = Counter(marks=len(marks))
    for j, a in enumerate(marks):
        t = a[0]
        if t > y.shape[1] - 210 * W:
            counts["edge"] += 1
            continue
        if not counts["issues"]:
            end = (t + 20 * W) * 6
            test = np.stack(
                [
                    filtered(np.pad(raw[:end, c] / 32768.0, (0, 28800)))
                    for c in (2, 4, 3)
                ]
            )
            assert [x for x in detect(test) if x[0] <= t] == marks[: j + 1]
        counts["issues"] += 1
        if j + 1 == len(marks):
            counts["no_next"] += 1
            continue
        b = marks[j + 1]
        gap = b[0] - t
        if not 70 * W <= gap <= 130 * W:
            counts["outside"] += 1
            continue
        window = "early" if gap <= 100 * W else "late"
        if not different(a, b):
            counts[window + "_close"] += 1
            continue
        counts[window] += 1
        prior = [
            p[0]
            for p in marks[:j]
            if t - 1000 * W <= p[0] < t - 20 * W
            and max(abs(p[1] - b[1]), abs(p[2] - b[2])) <= W
        ]
        history = (
            "missing"
            if t < 1110 * W
            else "short"
            if len(prior) < 2
            else "hit"
            if abs(2 * prior[-1] - prior[-2] - b[0]) <= 15 * W
            else "miss"
        )
        yield dict(file=file, kind=window, i=j, history=history, **audit(y, a, b, raw))
    print("field", file, dict(counts))


def attempt(y, centers):
    marks = detect(y)
    target = centers[:, 0]
    if not marks:
        return {"status": "noA"}
    j = min(range(len(marks)), key=lambda j: abs(marks[j][0] - target[0]))
    a = marks[j]
    if abs(a[0] - target[0]) > W:
        return {"status": "noA"}
    if j + 1 == len(marks) or abs(marks[j + 1][0] - target[1]) > W:
        return {"status": "noB"}
    b = marks[j + 1]
    if not (70 * W <= b[0] - a[0] <= 100 * W and different(a, b)):
        return {"status": "gate"}
    row = audit(y, a, b)
    oracle = centers[:, 1:] - centers[:, :1]
    actual = [[row[p + c] for c in "541"] for p in "ab"]
    return dict(row, error=int(np.max(abs(actual - oracle))))


def challenge(y, donors, file, bottom):
    depths = np.array([90, 65, 115, 15])
    for i in range(180):
        x = 150 + 30 * (i % 3)
        z = (165 + 5 * ((i // 3) % 3)) if bottom else (160 + 30 * ((i // 3) % 3))
        image = 520 - z if bottom else -z
        ranges = np.hypot(x, np.array([[z], [image]]) - depths)
        ms = (ranges - ranges[0, 0]) / 1.5
        if not 70 <= ms[1, 0] <= 100:
            yield {"file": file, "i": i, "kind": "background", "status": "geometry"}
            continue
        centers = np.rint((ms + 150) * W).astype(int)
        t = (200 + 300 * i) * W
        bg = y[:, t - 150 * W : t + 170 * W]
        level = 60 * np.median(abs(y[0, t - 100 * W : t]))
        yield dict(file=file, i=i, kind="background", **attempt(bg, centers))
        first = donors[i % len(donors)]
        other = donors[(i + len(donors) // 2) % len(donors)]
        for condition in ("plain", "spread"):
            for kind, late in (("copy", first), ("other", other)):
                if condition == "spread":
                    late = late + 0.8 * np.r_[np.zeros(8), late[:-8]]
                    late = late / max(abs(late))
                trial = bg.copy()
                for path, pulse in enumerate((first, late)):
                    for ch, k in enumerate(centers[path]):
                        gain = (
                            (1, 0.32 if bottom else -0.68)[path]
                            * level
                            * ranges[0, 0]
                            / ranges[path, ch]
                        )
                        trial[ch, k - 48 : k + 48] += gain * pulse
                yield dict(
                    file=file,
                    i=i,
                    kind=condition + "_" + kind,
                    **attempt(trial, centers),
                )


def main(folder, output, bottom):
    rows = []
    for file in (3, 9):
        raw = read(folder, file)
        y = np.stack([filtered(raw[:, c] / 32768.0) for c in (2, 4, 3, 0)])
        donors = list(templates(read(folder, 12 - file), 12 - file))
        print("donors", 12 - file, len(donors))
        rows.extend(field(y, raw, file))
        rows.extend(challenge(y, donors, file, bottom))
    for row in rows:
        row["path"] = "bottom" if bottom else "surface"
    with output.open("w") as stream:
        writer = csv.DictWriter(stream, sorted(set().union(*(r.keys() for r in rows))))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--bottom", action="store_true")
    main(**vars(parser.parse_args()))
