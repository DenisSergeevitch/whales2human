"""T-85. Challenge a pulse-lag measurement on three synchronized channels."""
import argparse
import csv
import hashlib
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.fft import irfft, next_fast_len, rfft
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, find_peaks, sosfilt, sosfiltfilt

MS = 288  # samples per ms in the array recording
BAND = butter(3, [3000, 20000], fs=MS*1000, btype="bandpass", output="sos")
# SHA-256 of concatenated binary SHA-256 digests in file-number order.
PILOT = "9905f80a0132bb8f6dfb1d305dd597fd4b6f97c446e2fabce744d459b159d20d"
RESERVE = "7d1ca9e4992f1d0ed28ad61886205fd1158df39330f88691015177847956678a"
CLIPS = "f5b5f3115fc07a30258fc2db369a1ea259a2339a428027b56fe818906e241348"
CODAS = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def checked(files, digest):
    combined = hashlib.sha256()
    for path in files:
        combined.update(hashlib.sha256(path.read_bytes()).digest())
    if combined.hexdigest() != digest:
        raise ValueError("Input digest mismatch. See the file list in experiments/README.md.")


def find_clips(root):
    """Seek the selected S19A timing patterns in the S07 stereo subset."""
    files = [root / "S07" / f"{i}.wav" for i in range(1204, 1423)]
    checked(files, CLIPS)
    path = root / "retagged/codas.csv"
    if hashlib.sha256(path.read_bytes()).hexdigest() != CODAS:
        raise ValueError("Wrong S19A table")
    with path.open(newline="", encoding="utf-8-sig") as f:
        rows = dict(enumerate(csv.DictReader(f), 2))
    band = butter(3, [2500, 20000], fs=120000, btype="bandpass", output="sos")
    hits = Counter()
    for file in files:
        rate, stereo = wavfile.read(file)
        if rate != 120000 or stereo.shape[1] != 2 or len(stereo) < rate:
            raise ValueError(file.name)
        for channel, raw in enumerate(stereo.T, 1):
            power = uniform_filter1d(sosfiltfilt(band, raw.astype(float))**2, 24)
            peaks = find_peaks(power, height=64*np.median(power), distance=1440)[0] / rate
            if len(peaks) < 5:
                continue
            for row in (3554, 3555):
                gaps = [float(rows[row][f"ICI{k}"]) for k in range(1, 5)]
                for kind, g in (("forward", gaps), ("reversed", gaps[::-1])):
                    expected = peaks[:, None] + np.cumsum(g)
                    err = abs(expected[:, None, :] - peaks[:, None]).min(axis=1).max(axis=1)
                    for ms in (1, 2):
                        if err.min() <= ms/1000:
                            print(file.name, channel, row, kind, peaks[err.argmin()], err.min())
                            hits[ms, kind] += 1
    for ms in (1, 2):
        print(len(files), "clips within", ms, "ms, forward", hits[ms, "forward"],
              "reversed", hits[ms, "reversed"])


def channel(raw):
    y = sosfilt(BAND, raw)
    rms = np.sqrt((y.reshape(-1, 72)**2).mean(axis=1))
    peaks = find_peaks(rms, height=8*np.median(rms), distance=40)[0]
    peaks = peaks[(peaks > 40) & (peaks < len(rms)-40)]
    t = 72*peaks + abs(y[72*peaks[:, None] + np.arange(72)]).argmax(axis=1)
    leading = y[t[:, None] + np.arange(-100, 100)]
    leading /= np.linalg.norm(leading, axis=1)[:, None]
    return t, leading, y[t[:, None] + np.arange(-MS, 10*MS)]


def similarity(a, b):
    """Two 200-sample unit vectors, allowing ±64 samples relative delay."""
    return abs(np.correlate(a, b, "full")[135:264]).max()


def link(left, right, shift=0):
    """One-to-one matches based on the leading waveform, blind to pulse lags."""
    times, templates, _ = left
    other, alternatives, _ = right
    matches = []
    for i, t in enumerate(times):
        a, b = np.searchsorted(other, t + shift + np.array([-55, 55])*MS)
        if b <= a:
            continue
        scores = [similarity(templates[i], wave) for wave in alternatives[a:b]]
        j = int(np.argmax(scores))
        if scores[j] >= .70:
            matches.append((i, j+a, scores[j]))
    best = {j: i for i, j, _ in sorted(matches, key=lambda k: k[2])}
    return {i: j for j, i in best.items()}


def blocks(times):
    used = set()
    for i in range(len(times)):
        if i in used:
            continue
        seq = [i]
        for j in range(i+1, len(times)):
            dt = times[j, 0] - times[seq[-1], 0]
            if dt > 750*MS:
                break
            if dt < 30*MS or j in used:
                continue
            delays = times[j] - times[i]
            if max(abs(delays - delays[0])) <= .5*MS:
                seq.append(j)
                if len(seq) == 6:
                    used.update(seq)
                    yield seq
                    break


def lags(waves, end):
    """Linear autocorrelations for six clicks by three receivers."""
    w = waves[:, :, :(end+1)*MS]
    size = next_fast_len(2*w.shape[-1]-1)
    corr = abs(irfft(abs(rfft(w, n=size))**2, n=size))
    strength = corr[:, :, MS:7*MS+1] / corr[:, :, :1]
    return strength.argmax(axis=-1), strength.max(axis=-1), strength


def quality(peak, height):
    triples = peak.reshape(2, 3, 3)
    change = abs(np.median(triples[1], axis=0) - np.median(triples[0], axis=0))
    valid = (height.min(axis=0) >= .10) & (np.ptp(triples, axis=1).max(axis=0) <= .30*MS)
    return valid, change / MS


def rivals(curves, peak, height, shift=0):
    targets = peak[::-1] + shift
    if np.any((targets < 0) | (targets >= curves.shape[1]) | (abs(targets - peak) <= .1*MS)):
        return None
    for wave, center, minimum in zip(curves, targets, .80*height):
        local = find_peaks(wave, height=minimum)[0]
        if not np.any(abs(local - center) <= .05*MS):
            return False
    return True


def rotate_clicks(main, totals):
    """Exploratory control. Keep both channels' lag distributions within each block."""
    peak, height, curves = main
    for i in range(6):
        same = None
        for shift in range(6):
            pair = ([i, (i+shift) % 6], [0, 1])
            p, h = peak[pair], height[pair]
            if min(h) < .10 or abs(p[0] - p[1]) < .30*MS:
                continue
            hit = int(rivals(curves[pair], p, h))
            if shift == 0:
                same = hit
                continue
            totals[shift-1, :2] += (1, hit)
            if same is not None:
                totals[shift-1, 2:] += (1, same, hit)


def measure(times, waves, details, rotations):
    counts = Counter(blocks=1)
    main = lags(waves, 8)
    longer = lags(waves, 10)
    rotate_clicks(main, rotations)
    for label, (peak, height, _) in (("main", main), ("long", longer)):
        valid, change = quality(peak, height)
        if not valid[:2].all():
            continue
        counts[label] += 1
        counts[label + "_three"] += int(valid[2])
        counts[label + "_either"] += int(max(change[:2]) >= .20)
        if min(change[:2]) <= .15 and max(change[:2]) >= .25:
            counts[label + "_split"] += 1
            print(label, "split, ch3 sample", times[0, 0], "changes ms", change.round(4),
                  "ch5 valid", bool(valid[2]))
            if details:
                for name, (p, h, c) in (("main", main), ("long", longer)):
                    print(name, "winner samples by channel", (p.T+MS).tolist())
                    for i, j in zip(*np.where(main[0] != longer[0])):
                        at = [main[0][i, j], longer[0][i, j]]
                        print(name, "channel", j+3, "sample", times[i, j],
                              "heights at both lags", c[i, j, at].round(7))
    for i in range(6):
        peak, height, curves = (x[i, :2] for x in main)
        if height.min() < .10:
            continue
        counts["clean"] += 1
        j = (i+1) % 6
        if main[1][j, 1] >= .10:
            counts["rotation_n"] += 1
            counts["aligned"] += int(abs(peak[0] - peak[1]) <= .10*MS)
            counts["rotated"] += int(abs(peak[0] - main[0][j, 1]) <= .10*MS)
        if abs(peak[0] - peak[1]) < .30*MS:
            continue
        counts["apart"] += 1
        for offset in (-144, 144):
            seen = rivals(curves, peak, height, offset)
            key = "minus" if offset < 0 else "plus"
            if seen is not None:
                counts[key + "_n"] += 1
                counts[key] += int(seen)
        if not rivals(curves, peak, height):
            continue
        counts["rivals"] += 1
        other, h, c = (v[i, :2] for v in longer)
        if h.min() >= .10 and max(abs(other - peak)) <= .05*MS and rivals(c, other, h):
            counts["persistent"] += 1
            if details:
                print("persistent, samples", *times[i], "peak ms", *(1+peak/MS).round(4),
                      "height", *height.round(5))
                heads = waves[i, :, MS-100:MS+100]
                a, b, d = heads / np.linalg.norm(heads, axis=1)[:, None]
                print("leading similarity", round(float(similarity(a, b)), 4),
                      round(float(similarity(a, d)), 4),
                      "ch5 peak ms", round(float(1+main[0][i, 2]/MS), 4))
                for wave, rival in zip(curves, peak[::-1]):
                    peaks = find_peaks(wave)[0]
                    near = peaks[abs(peaks-rival) <= .05*MS]
                    k = near[wave[near].argmax()]
                    print("competing lag, samples", k+MS, "height", round(float(wave[k]), 5))
    return counts


def minute(path, details, rotations):
    rate, raw = wavfile.read(path, mmap=True)
    seconds = 48 if "_file030__" in path.name else 60
    if rate != MS*1000 or raw.shape != (seconds*rate, 5):
        raise ValueError(path.name)
    channels = [channel(raw[:, j]) for j in (2, 3, 4)]
    a, b, c = channels
    counts = Counter(anchors=len(a[0]))
    right = link(a, c)
    for shift in (1000*MS, 0):
        left = link(a, b, shift)
        indices = [(i, left[i], right[i]) for i in sorted(left.keys() & right.keys())]
        rows = np.array(indices, int).reshape(-1, 3)
        times = np.stack([ch[0][idx] for ch, idx in zip(channels, rows.T)], axis=1)
        if shift:
            counts["decoy_links"] = len(times)
            counts["decoy_blocks"] = len(list(blocks(times)))
            continue
        counts["links"] = len(times)
        for seq in blocks(times):
            waves = np.stack([ch[2][idx] for ch, idx in zip(channels, rows[seq].T)], axis=1)
            counts.update(measure(times[seq], waves, details, rotations))
    return counts


def report(c):
    def ratio(key, denominator):
        return c[key]/c[denominator] if c[denominator] else np.nan
    decoy = (ratio("minus", "minus_n") + ratio("plus", "plus_n")) / 2
    return ratio("rivals", "apart") - decoy


def run(args):
    if args.clips:
        find_clips(args.root)
        return
    numbers = range(11, 31) if args.reserve else range(1, 11)
    files = [next((args.root/"S06").glob(f"mergedwav_master_*_deployment1_file{i:03}__*.wav"))
             for i in numbers]
    checked(files, RESERVE if args.reserve else PILOT)
    per_file = []
    rotations = np.zeros((5, 5), dtype=int)
    for i, path in zip(numbers, files):
        print("File", i, flush=True)
        counts = minute(path, args.details, rotations)
        print(dict(counts))
        per_file.append(counts)
    total = sum(per_file, Counter())
    effects = [report(total - c) for c in per_file]
    print("Total", dict(total))
    print("Minutes with persistent reversals", sum(c["persistent"] > 0 for c in per_file))
    print("Reversal fraction minus control", report(total), "omit one", min(effects), max(effects))
    print("Within-block shift, eligible, hits, common, same hits, shifted hits")
    for shift, row in enumerate(rotations, 1):
        print(shift, *row)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    stage = parser.add_mutually_exclusive_group()
    stage.add_argument("--reserve", action="store_true", help="score minutes 011–030")
    stage.add_argument("--clips", action="store_true", help="S07 timing search only")
    parser.add_argument("--details", action="store_true", help="show persistent reversal samples")
    run(parser.parse_args())
