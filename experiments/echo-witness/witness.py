"""Recompute witness cosines from WAVs and saved centers, without the detector."""

import csv
import math
import sys
import wave
from pathlib import Path

import numpy as np
from scipy import signal


def audio(folder, file):
    path = next(folder.glob(f"*deployment1_file{file:03d}__*.wav"))
    with wave.open(str(path)) as stream:
        return np.frombuffer(stream.readframes(stream.getnframes()), "<i2").reshape(
            -1, 5
        )


def band(samples):
    fir = signal.firwin(121, 1 / 6, window=("kaiser", 5.0))
    down = signal.fftconvolve(samples, fir, mode="same")[::6]
    b, a = signal.butter(4, [3000 / 24000, 19500 / 24000], "bandpass")
    return signal.lfilter(b, a, down)


def pulses(folder, file):
    raw = audio(folder, file)
    with (
        Path(__file__).resolve().parents[1] / "multi-scene" / "selection.csv"
    ).open() as stream:
        for r in csv.DictReader(stream):
            if int(r["file"]) == file:
                n = int(r["sample"]) + 2880000 * int(r["block"])
                trace = band(np.pad(raw[n - 160 : n + 310, 2] * np.hanning(470), 600))
                k = abs(trace).argmax()
                yield trace[k - 48 : k + 48] / abs(trace[k])


def rebuild(r, witness, ref, templates):
    i = int(r["i"])
    t = 9600 + 14400 * i
    clip = witness[t - 7200 : t + 8160].copy()
    level = np.median(abs(ref[t - 4800 : t])) * 60
    x = (150, 180, 210)[i % 3]
    bottom = r["path"] == "bottom"
    z = ((165, 170, 175) if bottom else (160, 190, 220))[(i % 9) // 3]
    length = math.hypot(x, z - 90)
    for sign, gain in [(1, 1), (-1, 0.32 if bottom else -0.68)]:
        path = math.hypot(x, (520 - z if bottom and sign < 0 else z * sign) - 15)
        k = 7200 + round(32 * (path - length))
        index = i
        if sign < 0 and r["kind"].endswith("other"):
            index += len(templates) // 2
        pulse = templates[index % len(templates)]
        if sign < 0 and r["kind"].startswith("spread"):
            pulse = signal.lfilter([1] + [0] * 7 + [0.8], [1], pulse)
            pulse /= abs(pulse).max()
        clip[k - 48 : k + 48] += pulse * gain * level * length / path
    return clip


def verify(folder, data, file):
    templates = list(pulses(folder, 12 - file))
    raw = audio(folder, file)
    witness, ref = [band(raw[:, c] / 32768.0) for c in (0, 2)]
    errors = []
    for r in data:
        if r["file"] != str(file) or r["status"] != "ok":
            continue
        x = (
            witness
            if r["kind"] in ("early", "late")
            else rebuild(r, witness, ref, templates)
        )
        a, b = [int(r[k]) + int(r[k + "1"]) for k in ("a", "b")]
        left = x[a - 38 : a + 38]
        right = np.lib.stride_tricks.sliding_window_view(x[b - 44 : b + 44], 76)
        score = max(abs(right @ left) / np.sqrt((left @ left) * (right**2).sum(axis=1)))
        errors.append(abs(score - float(r["hidden"])))
    print(file, len(errors), "witness comparisons", "max difference", max(errors))
    assert max(errors) < 1e-8


if __name__ == "__main__":
    with open(sys.argv[2]) as stream:
        data = list(csv.DictReader(stream))
    for file in (3, 9):
        verify(Path(sys.argv[1]), data, file)
