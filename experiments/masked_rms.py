"""Stereo RMS diagnostic A. Run on masked clips before opening any matching key."""
import csv
from itertools import combinations
from pathlib import Path
import sys
import wave

import numpy as np
from scipy.signal import butter, find_peaks, sosfiltfilt

RATE = 120000
MS = RATE // 1000
BANDS = ((3000, 30000, 13), (2000, 20000, 19), (5000, 35000, 9))


def read_clip(path):
    with wave.open(str(path)) as f:
        if (f.getframerate(), f.getsampwidth(), f.getnchannels(), f.getnframes()) != (RATE, 2, 2, 80*MS):
            raise ValueError("Expected 80 ms of stereo 16-bit 120 kHz PCM")
        return np.frombuffer(f.readframes(80*MS), dtype="<i2").reshape(80*MS, 2)


def channel(x, width):
    rms = np.sqrt(np.convolve(x*x, np.ones(width)/width, mode="same"))
    noise = max(1., np.median(np.r_[rms[2*MS:20*MS], rms[60*MS:78*MS]]))
    peaks, _ = find_peaks(rms, height=6*noise, prominence=.20*rms, wlen=121)
    out = {}
    for p in sorted(peaks, key=lambda i: (-rms[i], i)):
        if 22*MS <= p < 58*MS and all(abs(q-p) >= 84 for q in out):
            floor = max(.25*rms[p], 3*noise)
            front = p
            while front > p-42 and rms[front-1] >= floor:
                front -= 1
            out[p] = (front, front == p-42, rms[p]/noise)
    return out


def nearest(a, b, limit):
    if not a or not b:
        return {}
    def closest(x, values):
        return min(values, key=lambda y: (abs(x-y), y))
    pairs = {}
    for i in sorted(a):
        j = closest(i, b)
        if abs(i-j) <= limit and closest(j, a) == i:
            pairs[i] = j
    return pairs


def measure(pcm, band):
    lo, hi, width = band
    sos = butter(4, [lo, hi], btype="bandpass", fs=RATE, output="sos")
    waveforms = sosfiltfilt(sos, pcm, axis=0)
    left, right = [channel(x, width) for x in waveforms.T]
    pairs = nearest(left, right, 36)
    hits = {(l+r)/2: ((l, *left[l]), (r, *right[r])) for l, r in pairs.items()}
    return waveforms, hits, len(left)-len(hits), len(right)-len(hits)


def lag(x, p):
    k = int(p+.5)
    a = x[k-24:k+25, 0]
    b = np.lib.stride_tricks.sliding_window_view(x[k-36:k+37, 1], 49)
    a = a - a.mean()
    b = b - b.mean(axis=1, keepdims=True)
    norm = np.linalg.norm(a)*np.linalg.norm(b, axis=1)
    corr = np.divide(b@a, norm, where=norm > 0, out=np.zeros(len(b)))
    strength = abs(corr)
    j = strength.argmax()
    rival = strength[abs(np.arange(len(b))-j) >= 3].max()
    ok = 0 < j < 24 and strength[j] >= .65 and strength[j]-rival > .05
    return j-12, corr[j], rival, ok


def suggest(detections, clipped):
    candidates = []
    for a, b, c in combinations(sorted(detections), 3):
        if not any(35*MS <= t <= 45*MS for t in (a, b, c)):
            continue
        if not (180 <= b-a <= 1200 and 180 <= c-b <= 1200 and abs(2*b-a-c) <= 12):
            continue
        offsets = [detections[t] for t in (a, b, c)]
        if max(offsets)-min(offsets) <= 3:
            candidates.append((c-a)/2)
    if not candidates:
        return 0, "", "", "", "rail" if clipped else "no_triplet"
    low, high = min(candidates), max(candidates)
    flag = "rail" if clipped else ("ambiguous" if high-low > 12 else "suggested")
    spacing = ms(np.median(candidates)) if flag == "suggested" else ""
    return len(candidates), ms(low), ms(high), spacing, flag


def ms(samples):
    return f"{samples/MS:.7f}"


def analyze(pcm, label):
    clipped = int(((pcm == 32767) | (pcm == -32768)).sum())
    main, first, second = [measure(pcm, band) for band in BANDS]
    x, hits, only_l, only_r = main
    other = [(variant[1], nearest(hits, variant[1], 30)) for variant in (first, second)]
    rows, eligible = [], {}
    for t, pair in hits.items():
        variants = [pair] + [table[links[t]] for table, links in other if t in links]
        all_hits = [h for stereo in variants for h in stereo]
        times, fronts, censored, _ = zip(*all_hits)
        delay, rho, rival, resolved = lag(x, t)
        stable = len(variants) == 3
        if stable and resolved:
            eligible[t] = delay
        l, r = pair
        rows.append([label, ms(t), ms(l[0]), ms(r[0]), ms(l[1]), ms(r[1]),
                     f"{l[3]:.4f}", f"{r[3]:.4f}", len(variants), ms(min(times)),
                     ms(max(times)), ms(min(fronts)), ms(max(fronts)), int(any(censored)),
                     delay, f"{rho:.6f}", f"{rival:.6f}", int(resolved)])
    central = sum(35*MS <= t <= 45*MS for t in hits)
    status = "absent" if not central else ("multiple" if central > 1 else "one")
    summary = [label, len(hits), only_l, only_r, central, status, len(eligible), clipped,
               *suggest(eligible, clipped)]
    return rows, summary


def main(folder, output):
    clips = sorted(p for p in folder.iterdir() if p.suffix.lower() == ".wav")
    if len(clips) != 26 or len(set(p.stem for p in clips)) != len(clips):
        raise ValueError("Expected 26 distinct masked window names")
    rows = [analyze(read_clip(path), path.stem) for path in clips]
    output.mkdir(exist_ok=True, parents=True)
    fields = [
        "id peak_ms left_ms right_ms front_l_ms front_r_ms rms_l_over_noise rms_r_over_noise "
        "passes peak_min_ms peak_max_ms front_min_ms front_max_ms censored lag_samples "
        "correlation rival_abs resolved",
        "id stereo only_l only_r central central_status stable_resolved rails "
        "triplets min_ms max_ms estimate_ms status"]
    for i, name in enumerate(["rms_peaks", "rms_windows"]):
        with (output / (name+".tsv")).open("x", newline="") as f:
            writer = csv.writer(f, delimiter="\t", lineterminator="\n")
            writer.writerow(fields[i].split())
            for peaks, window in rows:
                writer.writerows(peaks if i == 0 else [window])


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
