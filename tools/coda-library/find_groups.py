"""Exploratory screen for isolated groups in one minute of 10 kHz mono audio."""
import argparse
import csv
import hashlib
from pathlib import Path
import sys

import numpy as np
from scipy import signal
import soundfile as sf


def uneven(gaps):
    # Samples at 10 kHz. Deliberately misses even rhythms.
    return (gaps.min() >= 450 and gaps.max() < 2.6 * gaps.min()
            and 600 <= np.median(gaps) <= 2200
            and gaps.std() >= .065 * gaps.mean()
            and np.max(abs(gaps[2:] - gaps[:-2])) >= 60)


def proposals(x):
    f, t, power = signal.spectrogram(x, 10000, nperseg=60, noverlap=50, nfft=64)
    power = power[(f >= 1800) & (f <= 4800)]
    floor = np.maximum(np.median(power, axis=1, keepdims=True), 1e-20)
    contrast = np.mean(10 * np.log10(1 + power / floor), axis=0)
    peaks = signal.find_peaks(contrast, distance=26)[0]
    db = contrast[peaks]
    samples = np.rint(t[peaks] * 10000).astype(int)
    sos = signal.butter(4, (1800, 4750), fs=10000, btype='bandpass', output='sos')
    filtered = signal.sosfiltfilt(sos, x)
    seen = set()
    for threshold in range(8, 46):
        idx = np.flatnonzero(db >= threshold)
        if len(idx) < 5:
            break
        edges = np.r_[0, np.flatnonzero(np.diff(samples[idx]) > 2550) + 1, len(idx)]
        for j in np.flatnonzero((np.diff(edges) >= 5) & (np.diff(edges) <= 12)):
            group = idx[edges[j]:edges[j+1]]
            key = tuple(group)
            if key in seen:
                continue
            seen.add(key)
            p = samples[group]
            if p[0] < 20000 or p[-1] >= len(x) - 20000:
                continue
            if not uneven(np.diff(p)) or np.ptp(db[group]) > 13:
                continue
            lo, hi = samples.searchsorted([p[0] - 4000, p[-1] + 4000])
            other = db[lo:hi][abs(samples[lo:hi, None] - p).min(axis=1) > 300]
            if db[group].min() - other.max(initial=0) < .5:
                continue
            windows = filtered[p[:, None] + np.arange(-30, 31)]
            refined = p + abs(windows).argmax(axis=1) - 30
            if uneven(np.diff(refined)):
                yield refined


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('audio', type=Path)
    parser.add_argument('start', type=int, help='Whole seconds into the file')
    args = parser.parse_args()
    with sf.SoundFile(args.audio) as audio:
        if audio.samplerate != 10000 or audio.channels != 1:
            parser.error('Expected a 10 kHz mono recording')
        if args.start < 0 or (args.start + 60) * 10000 > len(audio):
            parser.error('Choose a full minute within the recording')
        audio.seek(args.start * 10000)
        x = audio.read(600000, dtype='float32')
    writer = csv.writer(sys.stdout)
    writer.writerow(['id', 'place', 'recording', 'sound', 'click_times_s', 'level', 'sources'])
    for marks in proposals(x):
        times = ' '.join(f'{args.start + sample / 10000:.4f}' for sample in marks)
        key = hashlib.sha256(f'{args.audio.name}/{times}'.encode()).hexdigest()[:16]
        writer.writerow(['coda-' + key, 'Unspecified', args.audio.stem, args.audio.name,
                         times, 'D', 'find_groups.py exploratory screen'])


if __name__ == '__main__':
    main()
