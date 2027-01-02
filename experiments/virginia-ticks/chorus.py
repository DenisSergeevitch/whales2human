#!/usr/bin/env python3
"""The published sound of Zhang and Katsnelson 2021 (doi:10.3389/fmars.2021.671965, Audio 1 to 3) by the rule of test C.  chorus.py Audio_1.WAV Audio_2.WAV Audio_3.WAV"""
import hashlib
import pathlib
import sys
from fractions import Fraction

import numpy as np
import soundfile
from scipy.signal import butter, find_peaks, hilbert, resample_poly, sosfiltfilt

import ticks

NAMES = {"4f9975bc9ac58295cc096ddec57a2f190ac37b00a7de0854ebcc7f6690a53653": "by day", "de3ea8f9a0adf97dd87b2c65c7bfc2c9ace4a0c93b2ff67d0f608b6c6cf8ddbb": "by night", "567b04aaf23e8c2f9d1d586754c19f77089fcc5aa459a4afbb4b2bcd9e6844c5": "example"}
for path in sys.argv[1:]:
    name = NAMES[hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()]; x, rate = soundfile.read(path, always_2d=True); q = Fraction(ticks.FS, int(rate)).limit_denominator(4000)
    y = sosfiltfilt(butter(4, [1500, 4300], "band", fs=ticks.FS, output="sos"), resample_poly(x[:, 0], q.numerator, q.denominator)); e = np.convolve(abs(hilbert(y)), np.ones(16) / 16, "same"); at = [i for i in find_peaks(e, height=8 * np.median(e), distance=320)[0] if 300 < i < len(y) - 700]
    rule = lambda at: np.array([ticks.twin(np.stack([y] * 4), np.array([i / ticks.FS])) for i in at]).reshape(-1, 3); r = rule(at); double = lambda r: (r[:, 0] > ticks.TWIN) & (r[:, 2] < ticks.THIRD); near = lambda r: double(r) & (abs(r[:, 1] - 4.3) <= 0.3); d = double(r)
    chance = rule(np.random.default_rng(3).integers(300, len(y) - 700, 2000))
    print(f"{name}, {len(x) / rate:.0f} s: {len(r)} loud pulses, {d.sum()} double" + (", 10/50/90% of the delay " + "/".join(f"{v:.2f}" for v in np.percentile(r[d, 1], (10, 50, 90))) + " ms" if d.any() else "") + f". Double with a delay of 4.0 to 4.6 ms: {near(r).sum()}. Of 2000 random moments {double(chance).mean():.0%} are double, {near(chance).mean():.1%} with such a delay")
