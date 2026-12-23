"""T-789. Spectral compatibility of a fixed, single-channel timing lead."""
from collections import defaultdict
import csv
from decimal import Decimal, ROUND_HALF_DOWN
from hashlib import sha256
from itertools import accumulate
from math import ceil, fsum
from pathlib import Path
import sys
import wave

import numpy as np
from scipy import ndimage, signal

HASHES = {
    "S19A/retag.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "S58B/codasp.csv": "770af6f8057d6b88ccbf18b815015955795cbd7b20ae65733153d28cf117cb5b",
    "S182C/clickspec.csv": "f9a0c5589022eb77c8947ed0b7db4c271ab4d8caa739cacf15fd7b6517ab1c60",
    "S07/493.wav": "8f45968062798575fe7c96f1b3393fee7f6c4c87d0e21525e91c06365eed7291",
    "S07/494.wav": "2d63eba0df1eaac9cd7e169215a6227ac3b302af716fcad88a310c01e9f328c4",
    "S07/1258.wav": "0dbd30ec7b080b2086603846cafe3e3cbdf6f2e2bf5d8cf85cf74df76921b47a",
    "S07/1260.wav": "91fc390f9609b00d98f28e2230da2d64427dea3520ca1979a6db01268d3b247c",
}
RATE = 120_000
FREQ = np.fft.rfftfreq(512, 1/RATE)
BINS = np.flatnonzero((FREQ >= 2000) & (FREQ < 10000))
# File, S19A line including header, coda number
CASES = [(1258, 56, 4985), (1260, 58, 4987), (493, 2180, 7107)]


def library(root):
    with (root/"S58B/codasp.csv").open(encoding="utf-8-sig", newline="") as f:
        labels = {int(r["codanum"]): r["autovpkcodastr"][:5] for r in csv.DictReader(f)}
    calls = defaultdict(dict)
    with (root/"S182C/clickspec.csv").open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        frequencies = np.array(next(reader)[2:], float)
        np.testing.assert_array_equal(frequencies[BINS], BINS*RATE/512)
        for row in reader:
            key, j = map(int, row[:2])
            if 1 <= j <= 5:
                if j in calls[key]:
                    raise ValueError("Duplicate spectrum")
                calls[key][j] = np.array([row[i+2] for i in BINS], float)
    if 7263 in calls or 7263 in labels:
        raise ValueError("Recheck eligibility for 494")
    codes = sorted(k for k in calls if len(calls[k]) == 5)
    raw = np.stack([[calls[k][j] for j in range(1, 6)] for k in codes])
    if not (np.isfinite(raw).all() and raw.min() >= 0 and raw.sum(axis=2).min() > 0):
        raise ValueError("Invalid spectral row")
    return codes, labels, raw


def channel(root, n):
    with wave.open(str(root/"S07"/f"{n}.wav"),"rb") as f:
        if f.getsampwidth()!=2 or f.getnchannels()!=2:
            raise ValueError(n)
        fs = f.getframerate()
        samples = np.frombuffer(f.readframes(f.getnframes()), "<i2")[1::2]
    return fs, samples.astype(float)


def control_anchor(x, fs):
    # Channel-wise T-81 detector from two_tag_audio.py.
    sos = signal.butter(3, (2000, 18000), "bandpass", fs=fs, output="sos")
    amplitude = abs(signal.sosfiltfilt(sos, x))
    radius = round(fs/1000)
    local = ndimage.maximum_filter1d(amplitude, 2*radius+1)
    ix = np.flatnonzero((amplitude == local) & (amplitude > 6*np.median(amplitude)))
    return min((int(j) for j in ix if abs(j-fs//2)<=radius),
               key=lambda j:(abs(j-fs//2),j))


def nearest(n, d):
    return (2*n+d-1)//(2*d)


def windows(samples, fs, anchor, row):
    x = samples if fs==RATE else signal.resample_poly(samples, 5, 2)
    start = nearest(anchor*RATE, fs)
    gaps = [row[f"ICI{j}"] for j in range(1,5)]
    ticks = [round(float(v)*10**7) for v in gaps]
    output = []
    for i,t in enumerate(accumulate(ticks, initial=0)):
        center = start + nearest(t*RATE, 10**7)
        j = center-18 + np.argmax(abs(x[center-18:center+19]))
        # Reconstruct independently of integer ticks and argmax.
        elapsed = sum(map(Decimal,gaps[:i]), Decimal(0))
        check = int((Decimal(anchor)*RATE/fs).to_integral_value(ROUND_HALF_DOWN))
        check += int((elapsed*RATE).to_integral_value(ROUND_HALF_DOWN))
        assert j==max(range(check-18, check+19), key=lambda k:abs(x[k]))
        if j<240 or j+180>len(x):
            raise ValueError("Incomplete window")
        output.append(x[j-240:j+180])
    return np.stack(output)


def evaluate(n, fs, x, anchor, row, key, catalogue):
    codes, labels, raw = catalogue
    segment = windows(x, fs, anchor, row)
    _, power = signal.welch(segment, fs=RATE, window="hann", nperseg=420,
                            nfft=512, detrend="constant")
    power = power[:, BINS]

    def norm(a):
        return a / a.sum(axis=-1, keepdims=True)

    per_click = np.sqrt(norm(power)*norm(raw)).sum(axis=2)
    scores = per_click.mean(axis=1)

    # Direct Fourier sums, explicit periodic Hann and squared distance
    # between square-root densities as an independent arithmetic check.
    samples = np.arange(420)
    taper = .5-.5*np.cos(2*np.pi*samples/420)
    fourier = np.exp(-2j*np.pi*np.outer(samples, BINS)/512)
    magnitude = abs(((segment-segment.mean(axis=1,keepdims=True))*taper) @ fourier)
    unit = magnitude / np.linalg.norm(magnitude, axis=1, keepdims=True)
    scaled = np.sqrt(raw)
    scaled /= np.linalg.norm(scaled, axis=2, keepdims=True)
    alternative = 1 - .5*np.sum((unit-scaled)**2, axis=2)
    np.testing.assert_allclose(alternative, per_click, rtol=0, atol=1e-10)
    index = codes.index(key)
    group = [i for i,k in enumerate(codes) if labels.get(k)==labels[key]]
    rank = int(sum(scores>=scores[index]))
    inside = int(sum(scores[group]>=scores[index]))
    alt = [fsum(v)/5 for v in alternative]
    assert rank == sum(v>=alt[index] for v in alt)
    assert inside == sum(alt[i]>=alt[index] for i in group)
    print(n, fs, anchor, key, labels[key], f"{scores[index]:.8f}",
          f"{rank}/{len(scores)}", f"{inside}/{len(group)}",
          "by click", *[f"{s:.6f}" for s in per_click[index]])
    return bool(scores[index]>=.85 and rank<=ceil(len(scores)/100)), inside==1


def main(root):
    for name,digest in HASHES.items():
        if sha256((root/name).read_bytes()).hexdigest()!=digest:
            raise ValueError(f"Verify {name}")
    with (root/"S19A/retag.csv").open(encoding="utf-8-sig",newline="") as f:
        rows = dict(enumerate(csv.DictReader(f),2))
    catalogue = library(root)
    assert rows[2330]["codaNUM2018"]=="7263" and channel(root,494)[0]==48000
    print("494 row 2330 code 7263 no published reference")
    calibrated = []
    for n,line,key in CASES:
        row = rows[line]
        assert int(row["codaNUM2018"])==key and int(row["nClicks"])>=5
        fs,x = channel(root,n)
        if n==493:
            assert fs==48000
            hit, best = evaluate(n,fs,x,24017,row,key,catalogue)
            verdict = ("inconclusive" if not all(calibrated) else
                       "compatible" if hit and best else "fails compatibility check")
            print("controls", sum(calibrated), "of", len(calibrated), "493", verdict)
        else:
            assert fs==RATE
            a = control_anchor(x,fs)
            calibrated.append(evaluate(n,fs,x,a,row,key,catalogue)[0])
            y = signal.resample_poly(x,2,5)
            b = nearest(a*48000, fs)
            calibrated.append(evaluate(n,48000,y,b,row,key,catalogue)[0])


if __name__=="__main__":
    main(Path(sys.argv[1]))
