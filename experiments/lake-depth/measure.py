"""Turn private ETH HDF5 recordings into derived measurements. See plan.md."""

import argparse
import csv
from datetime import datetime
from hashlib import sha256
from itertools import combinations
from pathlib import Path

import h5py
import numpy as np
from scipy import signal

from fetch import STOPS, index, verify


FS = 50_000
SAMPLES = 25 * FS
N = 10_000
MAX = 20_000
EARLY = 51_500
STARTS = {"M": 112_500, "H": 173_500, "R": EARLY}
WINDOWS = ("MM", "HH", "RR", "MH", "HM")
CHANNELS = ("Tetra-Top", "Tetra-A", "Tetra-B", "Tetra-C")
PAIRS = list(combinations(range(4), 2))
HIGH, LOW = (10_000, 20_000), (2_500, 7_200)


def filter_track(x, band):
    sos = signal.butter(4, band, fs=FS, btype="bandpass", output="sos")
    return signal.sosfiltfilt(sos, x, axis=0)


def slide(ref, x):
    """Cosines with each consecutive length-N segment of x."""
    if not (np.all(np.isfinite(x)) and np.all(np.isfinite(ref))):
        return None
    energy = np.r_[0.0, np.cumsum(x * x)]
    divisor = np.sqrt(np.dot(ref, ref) * (energy[N:] - energy[:-N]))
    if not np.all(divisor > 0):
        return None
    return signal.correlate(x, ref, mode="valid", method="fft") / divisor


def refine(y, k):
    a, b, c = y[k - 1:k + 2]
    return k + 0.5 * (a - c) / (a - 2 * b + c)


def candidates(ref, pressure):
    corr = slide(ref, pressure)
    if corr is None:
        return []
    env = np.abs(signal.hilbert(corr))
    i = np.flatnonzero((env[1:-1] > env[:-2]) &
                       (env[1:-1] >= env[2:]) &
                       (env[1:-1] >= max(0.08, 0.2 * env.max()))) + 1
    keep = []
    for k in sorted(i, key=lambda j: -env[j]):
        if all(abs(k - j) >= 9 for j in keep):
            keep.append(k)
        if len(keep) == 3:
            break
    return [(refine(env, k), env[k]) for k in keep]


def pressure_only(y, start, i, j):
    score = slide(y[start:start + N, i], y[start - 26:start + N + 26, j])
    if score is None:
        return None
    k = np.argmax(score)
    if k in (0, 52) or score[k] < 0.15:
        return None
    return refine(score, k) - 26, score[k]


def fmt(pair):
    return "-" if pair is None else f"{pair[0]:.10f},{pair[1]:.10f}"


def measure(drive, signals):
    """No coordinates, labels, shot order or array depths enter this step."""
    y = filter_track(signals, HIGH)
    peaks = {}
    for w in WINDOWS:
        t = STARTS[w[1]]
        peaks[w] = [candidates(drive[w[0]], y[t:t + N + MAX, i]) for i in range(4)]
    pairs = {}
    if all(peaks["MM"]):
        onset = EARLY + round(float(np.mean([min(c)[0] for c in peaks["MM"]])))
        for band, p in (("high", y), ("low", filter_track(signals, LOW))):
            pairs[band] = [pressure_only(p, onset, i, j) for i, j in PAIRS]
    else:
        pairs = {k: [None] * 6 for k in ("high", "low")}
    return peaks, pairs


def check(h, name, depth):
    src = h["Source"]
    start = src.attrs["Start Time"]
    dt = datetime.fromisoformat(start.decode())
    if (h.attrs["License"] != "CC-BY 4.0"
            or not name.startswith(dt.strftime("%Y-%m-%d--%H-%M-%S"))
            or src.attrs["Source Depth (m)"] != depth
            or src.attrs["Conversion (dB re uPa/V)"] != 180):
        raise ValueError(name)
    for node in ("Source", "Recorder-A", "Recorder-B", "Recorder-C"):
        obj = h[node]
        a = obj.attrs
        shape = (SAMPLES,) if node == "Source" else (SAMPLES, 4)
        if (obj.shape != shape or obj.dtype.str != "<f4" or a["Unit"] != "Pa"
                or a["Samples"] != SAMPLES or a["Sample Rate (Hz)"] != FS
                or a["Start Time"] != start or a["Duration (s)"] != 25
                or (datetime.fromisoformat(a["End Time"].decode()) - dt).total_seconds() != 25):
            raise ValueError((name, node))
        if node != "Source" and (a["Array Type"] != "Tetrahedron" or
                                 tuple(a["Channels"]) != CHANNELS or a["Array Size (m)"] != 0.7):
            raise ValueError((name, node, "array"))


def xy(obj):
    return np.array([obj.attrs[f"Position {k} (m)"] for k in ("X", "Y")])


def prepare(root):
    rows = {d: index(root, d, local_only=True) for d in (2, 4)}
    items = []
    for n in STOPS:
        for d in (2, 4):
            info = rows[d][n]
            path = root / Path(info.filename).name
            digest = verify(path, info)
            with h5py.File(path, "r") as f:
                check(f, path.name, d)
            items.append((path, digest, n, d))
    return items


def collect(items):
    headers = {
        "files": ["file", "sha256", "UTC", "MH", "MR", "HR"],
        "geometry": ["stop", "setting", "buoy", "side_m", "array_depth_m",
                     "source_minus_buoy_X_m", "source_minus_buoy_Y_m", "relative_buoy_Y_m"],
        "peaks": ["stop", "setting", "buoy", "window", *CHANNELS],
        "pairs": ["stop", "setting", "buoy", "band", *(f"{i}{j}" for i, j in PAIRS)],
    }
    tables = {k: [v] for k, v in headers.items()}
    for path, digest, n, d in items:
        print(path.name, flush=True)
        with h5py.File(path, "r") as f:
            src = f["Source"]
            x = filter_track(np.asarray(src, dtype=float), HIGH)
            drive = {k: x[t:t + N] for k, t in STARTS.items()}
            corrs = [np.corrcoef(drive[a], drive[b])[0, 1] for a, b in ("MH", "MR", "HR")]
            tables["files"].append([path.name, digest, src.attrs["Start Time"].decode(),
                                    *(f"{v:.10f}" for v in corrs)])
            for buoy in "ABC":
                key = [f"{n:02d}", d, buoy]
                obj = f[f"Recorder-{buoy}"]
                peaks, pairs = measure(drive, np.asarray(obj, dtype=float))
                pos = xy(obj)
                tables["geometry"].append([*key, obj.attrs["Array Size (m)"], obj.attrs["Array Depth (m)"],
                                           *(f"{v:.9f}" for v in xy(src) - pos), f"{pos[1]-1246234:.9f}"])
                for w, selected in peaks.items():
                    cells = [" ".join(map(fmt, c)) or "-" for c in selected]
                    tables["peaks"].append([*key, w, *cells])
                for band, scores in pairs.items():
                    tables["pairs"].append([*key, band, *map(fmt, scores)])
    return tables


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    items = prepare(args.directory)
    expected = Path(__file__).with_name("files.tsv")
    if expected.exists():
        with expected.open(encoding="utf8") as fh:
            digests = {r["file"]: r["sha256"] for r in csv.DictReader(fh, delimiter="\t")}
        if digests != {p.name: digest for p, digest, n, d in items}:
            raise ValueError("Input SHA-256 mismatch")
    args.output.mkdir(exist_ok=True, parents=True)
    for name, rows in collect(items).items():
        dest = args.output / (name + ".tsv")
        with dest.open("x", newline="", encoding="utf8") as fh:
            csv.writer(fh, delimiter="\t", lineterminator="\n").writerows(rows)
        print(sha256(dest.read_bytes()).hexdigest(), dest.name)


if __name__ == "__main__":
    main()
