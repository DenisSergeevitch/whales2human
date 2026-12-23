"""Render two S01 rhythms in synthetic tones. No recorded audio in the WAV."""

import csv
import hashlib
import sys
import wave
from pathlib import Path

import numpy as np

FS = 48000

MIX = np.array([[1, 0.42], [0.42, 1]])


def render(dst, starts):
    x = np.zeros((round(FS * 7.65), 2))
    t = np.arange(round(0.134 * FS)) / FS
    for channel, freq in enumerate((420, 945)):
        tone = (
            np.sin(2 * np.pi * freq * t)
            + 0.34 * np.sin(2 * np.pi * freq * 2.03 * t)
            + 0.22 * np.sin(2 * np.pi * freq * 3.54 * t)
        )
        pulse = tone * (1 - np.exp(-t / 0.00075)) * np.exp(-t / 0.021)
        for at in starts[channel]:
            j = round(at * FS)
            x[j : j + len(t), channel] += pulse
    out = np.rint((x @ MIX) * 14800)
    if np.max(abs(out)) > 30000:
        raise ValueError("clipping")
    with wave.open(str(dst), "wb") as f:
        f.setparams((2, 2, FS, 0, "NONE", "not compressed"))
        f.writeframes(out.astype("<i2").tobytes())


def verify(path, starts):
    with wave.open(str(path), "rb") as f:
        if (f.getframerate(), f.getnchannels(), f.getsampwidth()) != (FS, 2, 2):
            raise ValueError("format")
        pcm = np.frombuffer(f.readframes(f.getnframes()), dtype="<i2").reshape(-1, 2)
    recovered = pcm @ np.linalg.inv(MIX)
    for chan, want in enumerate(starts):
        idx = np.flatnonzero(abs(recovered[:, chan]) > 200)
        hits = idx[np.r_[True, np.diff(idx) > 0.03 * FS]] / FS
        if len(hits) != len(want) or max(abs(hits - want)) > 0.001:
            raise ValueError((hits, want))
        print(
            "channel",
            chan,
            "attacks",
            len(hits),
            "max onset error ms",
            round(max(abs(hits - want)) * 1000, 3),
        )
    peak = max(abs(pcm.astype(float)).max(axis=0))
    print("peak", peak, "seconds", len(pcm) / FS)
    if not 5000 <= peak < 30000:
        raise ValueError("level")


if __name__ == "__main__":
    src = Path(sys.argv[1]) / "dialogues.csv"
    dst = Path(sys.argv[2])
    with src.open("rb") as f:
        if (
            hashlib.file_digest(f, "sha256").hexdigest()
            != "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
        ):
            raise ValueError("S01 version")
    with src.open() as f:
        rows = list(csv.DictReader(f))
    starts = []
    for i, at in [(672, 0.28), (674, 2.15)]:
        row = rows[i - 2]
        t = np.cumsum(
            [0] + [float(row[f"ICI{j}"]) for j in range(1, int(row["nClicks"]))]
        )
        starts.append(np.r_[at + t, 4.15 + 2.5 * t])
    render(dst, starts)
    verify(dst, starts)
