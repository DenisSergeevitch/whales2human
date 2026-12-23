"""Alternative unlabelled S62R detector, fixed before examining its output.

Usage: python quiet_spectral.py remote detect-b.csv

Only 96 kHz WAVs, first channel. No worksheets or candidate inputs.
The two prominent examples in the earlier investigation were already
known. This provides a robustness check, not an independent encounter.

1. Filter at 3–24 kHz. Find 0.33 ms RMS peaks separated by >=6 ms
   exceeding 6x local median RMS. Estimate a positive autocorrelation
   peak at 1.8–5.2 ms over 7 ms around the event. Require >=0.13 of
   zero-lag power. Compare 21 one-kHz energy bands in 1.5 ms.
2. Find runs of 4–7 mutually plausible events. From each onset take
   the earliest compatible continuation at 60–450 ms. Require the
   pulse lag within 0.12 ms of the running median and 0.16 ms of the
   origin, level within 9 dB of the median and 12 dB of the origin,
   and normalized square-root band energy cosine >=0.90 with the
   running centroid and >=0.85 with the origin. Reject runs admitting
   another compatible event immediately before or after. Cap the ratio
   of longest to shortest gap at 4 and require at least one neighboring
   gap pair within a factor of 1.35. These limits sacrifice irregular or
   short calls and close clicks from different sources.
3. Select longest runs first, breaking ties by median autocorrelation,
   then time. Never reuse a click. Remove weaker parallel copies sharing
   >=4 marks with a constant delay of up to 350 ms (within 1.5 ms).
   Discarding such pairs can also remove real synchronous trains.

Output uses local seconds from first sample, dB = 20 log10 median
peak RMS in filtered int16 units, and median pulse lag in ms. No
individuals are assigned. Conditions and levels may affect detection.
"""
import argparse
import csv
from pathlib import Path

import numpy as np
from scipy import ndimage, signal
from scipy.io import wavfile

FS = 96000
MS = FS // 1000
SOS = signal.butter(4, (3000, 24000), fs=FS, btype="bandpass", output="sos")
SHORT = np.arange(-48, 96)
WEIGHT = signal.windows.tukey(len(SHORT), alpha=0.2)


def events(y):
    # Twelve-second blocks, with generous padding before filtering and
    # peak finding. The first 100 ms and last 100 ms use the nearest
    # available background block at the file boundary.
    for start in range(0, len(y), 12 * FS):
        left = max(0, start - FS)
        stop = min(len(y), start + 12 * FS)
        x = signal.sosfiltfilt(SOS, y[left:stop + FS].astype(float))
        p = np.maximum(0, ndimage.uniform_filter1d(x*x, size=32))
        size = FS // 10
        whole = len(p) // size
        if not whole:
            continue
        background = np.median(p[:whole*size].reshape(whole, size), axis=1)
        noise = ndimage.median_filter(background, size=3, mode="nearest")
        # Filter before applying the minimum distance between candidate peaks.
        threshold = np.repeat(np.r_[noise, noise[-1]], size)[:len(p)]
        peaks = signal.find_peaks(p, distance=6*MS, height=36*threshold)[0]
        peaks = peaks[(peaks + left >= start) & (peaks + left < stop)
                      & (peaks >= 72) & (peaks + 600 <= len(x)) & (p[peaks] > 0)]
        for k in peaks:
            segment = x[k-72:k+600]
            ac = np.correlate(segment, segment, mode="full")[len(segment)-1:]
            lag = 173 + ac[173:500].argmax()
            if ac[0] <= 0 or ac[lag] < .13 * ac[0]:
                continue
            spectrum = abs(np.fft.rfft(x[k+SHORT]*WEIGHT, n=192)[6:48])**2
            if spectrum.sum() > 0:
                yield (int(k+left), np.sqrt(p[k]), lag/MS, ac[lag]/ac[0],
                       np.sqrt(spectrum.reshape(21, 2).sum(axis=1)/spectrum.sum()))


def runs(marks):
    if len(marks) < 4:
        return []
    ticks, power, lag, pulse, spectrum = map(np.asarray, zip(*marks))
    db = 20*np.log10(power)

    def compatible(group, candidates):
        first = group[0]
        center = spectrum[group].mean(axis=0)
        center /= np.linalg.norm(center)
        return candidates[(abs(lag[candidates]-np.median(lag[group])) <= .12)
                          & (abs(lag[candidates]-lag[first]) <= .16)
                          & (abs(db[candidates]-np.median(db[group])) <= 9)
                          & (abs(db[candidates]-db[first]) <= 12)
                          & ((spectrum[candidates] @ center) >= .90)
                          & ((spectrum[candidates] @ spectrum[first]) >= .85)]

    def between(lo, hi):
        return np.arange(ticks.searchsorted(lo), ticks.searchsorted(hi, side="right"))

    options = []
    for i, t0 in enumerate(ticks):
        group = [i]
        while len(group) <= 7:
            tn = ticks[group[-1]]
            candidates = compatible(group, between(tn+60*MS, tn+450*MS))
            if not len(candidates):
                break
            group.append(int(candidates[0]))
        if not 4 <= len(group) <= 7:
            continue
        if len(compatible(group, between(t0-450*MS, t0-60*MS))):
            continue
        gaps = np.diff(ticks[group])
        if gaps.max() > 4*gaps.min():
            continue
        ratios = gaps[1:]/gaps[:-1]
        if min(np.maximum(ratios, 1/ratios)) > 1.35:
            continue
        options.append((-len(group), -np.median(pulse[group]), i, group))
    occupied = set()
    sequences = []
    for _, _, _, g in sorted(options):
        if occupied.isdisjoint(g):
            sequences.append((20*np.log10(np.median(power[g])), np.median(lag[g]), ticks[g]))
            occupied.update(g)
    kept = []
    for db_value, ipi, ts in sorted(sequences, key=lambda r: -r[0]):
        if not any(echo(ts, other) for _,_,other in kept):
            kept.append((db_value, ipi, ts))
    return sorted(kept, key=lambda r: r[2][0])


def echo(ts, other):
    limit = 350*MS
    if ts[0]-other[-1] > limit or other[0]-ts[-1] > limit:
        return False
    offsets = (ts[:,None]-other[None,:]).ravel()
    offsets = np.sort(offsets[np.abs(offsets) <= limit])
    # Four offsets inside a 3 ms span share a midpoint within 1.5 ms.
    # Minimum inter-click separation prevents using a peak twice.
    return np.any(offsets[3:]-offsets[:-3] <= 3*MS)


def main(directory, output):
    files = sorted(directory.glob("CETI*.WAV"))
    assert len(files) == 33
    total = 0
    with output.open("w", encoding="utf-8", newline="") as f:
        csvout = csv.writer(f)
        csvout.writerow(("rec","times","db","ipi"))
        for file in files:
            rate, y = wavfile.read(file, mmap=True)
            assert rate == FS and y.dtype == np.int16
            marks = list(events(y if y.ndim == 1 else y[:,0]))
            candidates = runs(marks)
            print(file.stem, "peaks", len(marks), "series", len(candidates), flush=True)
            total += len(candidates)
            for db, ipi, ts in candidates:
                times = " ".join(f"{t/FS:.6f}" for t in ts)
                csvout.writerow((file.stem,times,f"{db:.6f}",f"{ipi:.6f}"))
    print("Total series", total)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory",type=Path)
    parser.add_argument("output",type=Path)
    args = parser.parse_args()
    main(args.directory, args.output)
