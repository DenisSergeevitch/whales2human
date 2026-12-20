"""Two direction estimates on disjoint edges of a putative regular tetrahedron."""

import csv
from collections import Counter
from math import dist, sqrt
from pathlib import Path

import numpy as np
from scipy import ndimage, signal
from signals import HERE, Mark, Recording, verify

RATE = 100000
FIR = signal.firwin(97, [3500, 19000], pass_zero=False, fs=RATE).astype("f4")


def peaks(x):
    power = ndimage.uniform_filter1d(x.astype(float) ** 2, 21)
    block = RATE // 10
    history = power[: len(power) // block * block].reshape(-1, block)
    noise = np.r_[np.inf, np.median(history, axis=1)]
    maxima = ndimage.maximum_filter1d(power, 1601)
    idx = np.flatnonzero((power == maxima) & (power > 0))
    return idx[power[idx] > 25 * noise[idx // block]]


def edge(x, i, j, peak, margin):
    """Zero-based indices into the window centred on the Top arrival."""
    pulse = x[i, 40:-40]
    corr = np.correlate(x[j], pulse)
    energy = np.convolve(x[j] ** 2, np.ones(len(pulse)), "valid")
    corr /= np.sqrt(np.maximum(1e-40, energy * (pulse @ pulse)))
    k = int(corr.argmax())
    if k == 0 or k == len(corr) - 1 or corr[k] < peak:
        raise ValueError("weak")
    a, b, c = corr[k - 1 : k + 2]
    corr[max(0, k - 6) : k + 7] = 0
    if b - corr.max() < margin or a + c >= 2 * b:
        raise ValueError("rival")
    return 10 * (k - 40 + (a - c) / (2 * (a + c - 2 * b)))


def direction(times, side):
    # Four centered delays lie in a 3D subspace. Side length affects only the norm gate.
    v = np.array(times) - np.mean(times)
    size = np.linalg.norm(v)
    if not 610 <= size * sqrt(2) / side <= 750:
        raise ValueError("speed")
    return tuple(map(float, v / size))


def track(x, side):
    candidates = peaks(x[0])
    marks = []
    counts = Counter(peaks=len(candidates))
    for t in candidates:
        if t < 3800 or t + 3800 >= x.shape[1]:
            continue
        window = x[:, t - 110 : t + 111].astype(float)
        try:
            u, v, w = [edge(window, i, i + 1, 0.65, 0.08) for i in range(3)]
            primary = direction((0, u, u + v, u + v + w), side)
        except ValueError as e:
            counts["reject_" + str(e)] += 1
            continue
        try:
            j, k, tau13 = [edge(window, i, h, 0.50, 0.06) for i, h in ((0, 2), (0, 3), (1, 3))]
            other = direction((0, k - tau13, j, k), side)
            if dist(primary, other) > 0.06:
                other = None
        except ValueError:
            other = None
        marks.append(Mark(t / RATE, primary, other, int(t)))
    counts.update(local=len(marks), supported=sum(m.corroboration is not None for m in marks))
    return marks, counts


def read(path, day, encounter, side, stop=None):
    data = np.memmap(path, dtype="<f4", mode="r").reshape(4, -1)
    if stop is not None:
        data = data[:, : int(stop * RATE)]
    if not np.isfinite(data).all():
        raise ValueError(f"Non-finite pressure in {path.name}")
    x = np.stack([np.convolve(ch, FIR, mode="same") for ch in data])
    marks, counts = track(x, side)
    return Recording(path.name, day, encounter, "buoy", x.shape[1] / RATE - 0.038, marks, counts)


def manifest(split):
    if split == "extension":
        with (HERE / "extension.csv").open() as f:
            return list(csv.DictReader(f))
    with (HERE / "buoys.csv").open() as f:
        return [r for r in csv.DictReader(f) if r["split"] == split]


def slices(folder, split, second=False):
    prefix = "extension" if split == "extension" else "buoys-" + split
    rows = (HERE / (prefix + ".sha256")).read_text().splitlines()
    digests = {Path(p).name: sha for sha, p in (line.split() for line in rows)}
    for row in manifest(split):
        stem = Path(row["file"]).stem
        label = row["second"] if second else "B"
        if stem.startswith("2023-12-03") and label == "B":
            print("2023-12-03 Rec-B has no Top channel, 180 s unavailable")
            continue
        for start in row["starts"].split():
            path = folder / f"{stem}_{start}_{label}.f32"
            if path.stat().st_size != int(row["length"]) * RATE * 16:
                raise ValueError(f"Wrong duration for {path.name}")
            verify(path, digests[path.name])
            yield path, row["day"], stem


def controls(folder):
    import predict

    lines = (HERE / "check-windows.sha256").read_text().splitlines()
    hashes = {Path(p).name: sha for sha, p in (line.split() for line in lines)}
    with (HERE / "check-windows.csv").open() as f:
        for r in csv.DictReader(f):
            stem = Path(r["file"]).stem
            if stem.startswith("2023-12-04"):
                print(stem, "missing B Top")
                continue
            path = folder / f"{stem}_{r['starts']}_B.f32"
            verify(path, hashes[path.name])
            for side in (0.5, 0.4):
                rec = read(path, stem[:10], stem, side)
                _, cases, counts = next(predict.evaluate(rec))
                print(
                    stem[:10],
                    r["context"],
                    side,
                    "peaks, local, supported, stable, paired, scored",
                    counts["peaks"],
                    counts["local"],
                    counts["supported"],
                    counts["stable"],
                    len(cases),
                    counts["scored"],
                )
