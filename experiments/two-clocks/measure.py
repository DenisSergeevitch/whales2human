"""T-3326 central samples, measured on four hydrophones in local device coordinates."""

import argparse
from collections import Counter
import itertools
import json
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import signal
import soundfile as sf

from raw import HERE, PANEL, RECS, selected, table, verified

RATE = 16000
PAIRS = list(itertools.combinations(range(4), 2))
TAPS = np.arange(-144, 145) / 16
FILTER = signal.butter(4, [2500, 7200], btype="bandpass", fs=RATE, output="sos")


def samples():
    a, b = selected()
    txt = (PANEL / "echo-cases.txt").read_text()
    summary, positions = txt.split(
        "Unique pairs and ambiguous peaks, file samples: case W-A W-B R-A R-B\n"
    )
    raw = {int(v[0]): v[1:] for v in map(str.split, positions.splitlines()) if v}
    witness = {int(r[0]): int(r[1]) for r in map(str.split, summary.splitlines()[1:]) if r}
    assert len(witness) == len(a)
    for i, row in enumerate(a, 1):
        w = witness[i]
        assert int(row["target"]) == 1089 - w
        ticks = raw.get(i, [])
        if len(ticks) == 4 and all(t.isdigit() for t in ticks):
            digits = list(map(int, ticks))
            if w == 705:
                digits = digits[2:] + digits[:2]
        else:
            digits = []
        yield "close", i, row["day"].replace("-", ""), row, digits
    for row in b:
        values = [int(row[f"table_{v}_1"]) for v in "abcd"]
        yield row["reference"], int(row["pair"]), row["day"], row, values


def design(row):
    assert row["corner"] == "3" and int(row["samples_per_s"]) == RATE
    sites = np.zeros((4, 3))
    sites[[1, 3, 0]] = np.diag([float(row[name]) / 100 for name in ("x_cm", "y_cm", "up_cm")])
    # corr(i,j) peaks at arrival_i - arrival_j, positive for a source near j.
    return np.array([sites[j] - sites[i] for i, j in PAIRS]) * RATE / 1500


def angle(x, y):
    return math.degrees(math.acos(min(1.0, max(-1.0, float(np.dot(x, y))))))


def ray(filtered, raw, matrix, left):
    """Hann, Fourier interpolation, six pair offsets. Nominal 1500 m/s for the norm check."""
    s = slice(left, left + 96)
    if (raw[s] <= -1).any() or (raw[s] >= 1 - 2**-23).any():
        return None
    pulse = np.hanning(96)[:, None] * filtered[s]
    energy = np.linalg.norm(pulse, axis=0)
    spec = np.fft.rfft(pulse, axis=0, n=192)
    a, b = np.asarray(PAIRS).T
    cross = spec[:, a] * spec[:, b].conj()
    cross[-1] *= 0.5
    correlation = np.fft.irfft(cross, axis=0, n=192 * 16)[np.arange(-144, 145)] * 16
    correlation /= np.maximum(energy[a] * energy[b], 1e-24)
    peaks = correlation.max(axis=0)
    delay = TAPS[correlation.argmax(axis=0)]
    est = np.linalg.lstsq(matrix, delay, rcond=None)[0]
    size = float(np.linalg.norm(est))
    rms = float(np.mean((matrix @ est - delay) ** 2) ** 0.5)
    if peaks.min() < 0.4 or abs(size - 1) >= 0.12 or rms > 0.5:
        return None
    return (est / size).tolist()


def pick(folder, device, stamp, tick, matrix):
    path = folder / f"AMAR{device}.{stamp}.flac"
    header = sf.info(path)
    assert header.format == "FLAC" and header.channels == 4 and header.samplerate == RATE
    assert 3200 <= tick <= header.frames - 3200
    x, _ = sf.read(path, start=tick - 3200, frames=6400)
    band = signal.sosfiltfilt(FILTER, x, axis=0)
    return [ray(band, x, matrix, 3200 - offset) for offset in (24, 48)]


def measure(data):
    folder = verified(data)
    meta = {r["recorder"]: r for r in table(HERE.parent / "whale-minutes/recorders.csv")}
    mat = {d: design(meta[k]) for d, k in RECS.items()}
    rows = []
    readings = {}
    for label, idx, day, row, ticks in samples():
        case = dict(group=label, index=idx, day=day, ticks=ticks)
        rows.append(case)
        if not ticks:
            continue
        beams = []
        for i, tick in enumerate(ticks):
            dev = 384 if i < 2 else 705
            stamp = row["file" + str(dev)]
            key = dev, stamp, tick
            if key not in readings:
                readings[key] = pick(folder, *key, mat[dev])
            beams.append(readings[key])
        case["gap"] = [(ticks[1] - ticks[0]) / RATE, (ticks[3] - ticks[2]) / RATE]
        for name, col in [("main", 0), ("center", 1)]:
            vectors = [v[col] for v in beams]
            if all(v is not None for v in vectors):
                case[name] = [angle(vectors[j], vectors[j + 1]) for j in (0, 2)]
        if "center" in case and "main" in case:
            case["repeat"] = max(angle(*v) for v in beams)
    print("Unique peaks checked", len(readings))
    print(Counter((r["group"], "main" in r, "center" in r) for r in rows))
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    if args.out.resolve().is_relative_to(HERE.parents[1]):
        parser.error("Choose an external output")
    result = measure(args.data)
    with args.out.open("x") as out:
        json.dump(result, out, allow_nan=False)
