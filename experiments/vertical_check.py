"""Recheck waveform choices in vertical.py at 288 kHz using a different filter."""
import argparse
import hashlib
import wave
from pathlib import Path

import numpy as np
from scipy.signal import butter, fftconvolve, sosfiltfilt

# File, reference peak index at 72 kHz. First five by span, then by
# minimum absolute correlation among matches beyond the slower bound.
CASES = [(3, 1337550), (21, 3676600), (20, 3460572), (21, 3243615),
         (15, 240822), (10, 1942066), (5, 2822088), (4, 3322986),
         (4, 3258184), (8, 3292647)]


def check(path, point):
    with wave.open(str(path)) as stream:
        stream.setpos(point*4-28800)
        raw = np.frombuffer(stream.readframes(57600), "<i2").reshape(-1, 5)
    sos = butter(3, (2200, 25000), btype="bandpass", fs=288000, output="sos")
    y = sosfiltfilt(sos, raw.astype(float).T)
    ref = y[2, 28800-288:28800+288]
    lags = (np.arange(y.shape[1]-len(ref)+1)-28800+288)/288
    curves, best = {}, {}
    for channel in (1, 4, 5):
        x = y[channel-1]
        dot = fftconvolve(x, ref[::-1], mode="valid")
        norm2 = fftconvolve(x*x, np.ones(len(ref)), mode="valid")
        valid = (norm2 > .01*(ref@ref)) & (np.abs(lags) <= 68)
        cc = dot/np.sqrt(np.maximum(norm2, 1e-10)*(ref@ref))
        curves[channel] = np.where(valid, cc, 0)
        i = np.argmax(abs(curves[channel]))
        best[channel] = lags[i]
        print("channel", channel, f"lag {lags[i]:.4f} ms r {cc[i]:+.4f}")
    print("span ms", round(float(np.ptp([0, *best.values()])), 4))
    # Only one pairwise bound. A rival here need not fit the entire array.
    for moving, fixed in ((1, 4), (4, 1)):
        mask = np.abs(lags-best[fixed]) <= 80000/1536+1
        cc = np.where(mask, curves[moving], 0)
        for label, curve in (("positive", cc), ("either sign", abs(cc))):
            i = curve.argmax()
            if curve[i] > 0:
                print("move", moving, label, f"lag {lags[i]:.4f} ms r {cc[i]:+.4f}")
            else:
                print("move", moving, label, "none above floor")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--file", type=int, choices=sorted({n for n, _ in CASES}))
    args = parser.parse_args()
    manifest = Path(__file__).with_name("vertical.sha256").read_text().splitlines()
    for number, peak in CASES:
        if args.file and args.file != number:
            continue
        digest, name = manifest[number-1].split()
        file = args.root/name
        with file.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
                raise ValueError(f"Check release of {name}")
        print(number, peak)
        check(file, peak)
