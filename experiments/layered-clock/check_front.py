"""Recheck first-peak choices without using the production correlation functions."""

from collections import Counter
import json
import math
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from audit import audit
from check_calibration import get_points, signal
from layer import Model


def sequence(u, v, offset, size, left, right):
    a = u[offset : offset + size]
    b = v[offset + left : offset + size + right]
    assert len(b) == size + right - left
    a = a - a.mean()
    b = b - b.mean()
    nfft = 1 << (len(a) + len(b) - 2).bit_length()
    cc = np.fft.irfft(np.fft.rfft(b, nfft) * np.fft.rfft(a[::-1], nfft), nfft)[size - 1 : len(b)]

    def sums(x):
        c = np.cumsum(x)
        return c[size - 1 :] - np.r_[0, c[:-size]]

    scale = np.sqrt(np.maximum(0, sums(b * b) - sums(b) ** 2 / size)) * np.linalg.norm(a)
    return cc, np.where(scale > 0, scale, np.inf)


def indices(r):
    v = np.flatnonzero(r >= 0.15)
    return [
        int(i) for i in v if (i == 0 or r[i - 1] < r[i]) and (i + 1 == len(r) or r[i + 1] <= r[i])
    ]


def consensus(peaks):
    count = Counter()
    for data in peaks[1:]:
        count.update({x for a in data for x in range(a - 45, a + 46)})
    return min((t for t in peaks[0] if count[t] >= 2), default=None)


def long_set(u, matrix, width=65000):
    real = []
    envelope = []
    if width % 2:
        raise ValueError("The impulse response has odd length")
    for y in matrix:
        r, n = sequence(u, y, 12000, 20000, 0, width)
        real.append(indices(abs(r) / n))
        if len(real) == 1:
            top = int(np.argmax(abs(r) / n)) if real[0] else None
        # Discrete Hilbert transform for an odd-length trace.
        c = np.fft.fft(r)
        c[1 : width // 2 + 1] *= 2
        c[width // 2 + 1 :] = 0
        envelope.append(indices(abs(np.fft.ifft(c)) / n))
    return top, consensus(real), consensus(envelope)


def shorts(u, x, lag, radius):
    def locate(z):
        power = []
        starts = []
        for k in (5000, 8000):
            p, n = sequence(u, x, k, 2000, z - radius, z + radius)
            level = abs(p) / n
            power.append(np.max(level))
            starts.append(10 * (k - 5000 + z - radius + int(np.argmax(level))))
        return min(power) >= 0.15, tuple(starts)

    ok, v = locate(lag)
    return v if ok else None, locate(lag + 13700)[0]


def check(root, expected):
    from calibration_data import digest
    from front import PIN

    assert digest(root) == (1071, PIN)
    drives = [signal(root, f"u{j}") for j in range(129, 180)]
    keep = Counter()
    errors = {k: {} for k in ("top", "real", "envelope")}
    accepted = {k: set() for k in errors}
    shifted = Counter()
    outcomes = {k: Counter() for k in errors}
    for i in range(51):
        times = {k: [] for k in errors}
        sh = Counter()
        points = []
        for id_ in "ABCD":
            tag = str(i + 129) + id_
            data = [signal(root, f"p{tag}{m}") for m in range(4)]
            location = np.fromfile(root / ("x" + tag + ".f64"), dtype="<f8").reshape(3, 4)
            points.append(location)
            for k, lag, noise in zip(
                errors,
                long_set(drives[i], data),
                long_set(drives[i + (1 if i % 17 != 16 else -16)], data),
            ):
                assert noise is None
                if lag is None:
                    continue
                errors[k][tag] = (lag - 95) * 0.014691 - np.linalg.norm(
                    location[0, :3] - location[1, :3]
                )
                pair, wrong = shorts(drives[i], data[0], lag, 800)
                if wrong:
                    sh[k] += 1
                if pair is not None:
                    times[k].append(pair)
                    keep[k] += 1
        for k, t in times.items():
            shifted[k] += int(sh[k] == 4)
            if len(t) == 4:
                accepted[k].add(i)
                pts, movement = get_points(points, t)
                verdict = audit(pts, movement, list(zip(*t)), Model())
                outcomes[k][verdict[0]] += 1
    for k, d in errors.items():
        v = np.array(list(d.values()))
        rms = math.sqrt(np.mean(v * v))
        stats = expected[k]
        assert (len(v), keep[k], len(accepted[k])) == (
            stats["assigned"],
            stats["seconds"],
            stats["complete"],
        )
        assert math.isclose(rms, stats["errors"]["rms_m"], abs_tol=1e-6)
        assert math.isclose(np.max(abs(v)), stats["errors"]["max_abs_m"], abs_tol=1e-6)
        assert dict(outcomes[k]) == stats["outcomes"] and not shifted[k]
        assert accepted[k] == accepted["top"] and set(d) == set(errors["top"])
        worst = sorted(errors["top"], key=lambda t: -abs(errors["top"][t]))[:2]
        trimmed = math.sqrt(np.mean([x * x for t, x in d.items() if t not in worst]))
        print(
            k,
            len(v),
            len(accepted[k]),
            dict(outcomes[k]),
            "RMS",
            round(rms, 6),
            "without two largest original errors",
            round(trimmed, 6),
        )


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 3:
        raise SystemExit("check_front.py CALIBRATION FRONT_REPORT")
    check(Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text()))
