"""Does cleaning the sound erase clicks? Try it on your own recordings before you clean. Written in review, apart from the study's programs.

  uv run --no-project --with numpy --with scipy --with soundfile --with noisereduce==3.0.3 python clean_check.py LIST.csv [FOLDER]

LIST.csv has the columns sound (path of a WAV or FLAC file, under FOLDER if given), channel, day, clicks (times in seconds, separated by spaces).
A click counts as found when a peak at least 12 dB over the middle level lies within 5 ms of its mark (2 to 20 kHz, 1 ms means).
The bar is set on the sound before cleaning and kept. Only clicks found before cleaning count. Days with 20 such clicks or more count, all alike."""
import csv, sys
from collections import defaultdict
from pathlib import Path
import numpy as np, soundfile as sf, noisereduce as nr
from scipy import signal

def level(x, sr):
    b = signal.butter(4, [2000, min(20000, .47 * sr)], 'band', fs=sr, output='sos'); n = sr // 1000
    p = np.convolve(signal.sosfiltfilt(b, x) ** 2, np.ones(n) / n, 'same'); return 10 * np.log10(p + 1e-14)

def found(e, bar, marks, sr):
    p, _ = signal.find_peaks(e, height=bar, distance=int(.02 * sr)); p = p / sr
    return np.array([len(p) > 0 and np.abs(p - m).min() <= .005 for m in marks])

kept = {'steady noise': defaultdict(list), 'moving noise (default)': defaultdict(list)}; root = Path(sys.argv[2] if len(sys.argv) > 2 else '.')
for r in csv.DictReader(open(sys.argv[1])):
    x, sr = sf.read(root / r['sound'], dtype='float32', always_2d=True); x = x[:, min(int(r['channel'] or 0), x.shape[1] - 1)]; x = x / (np.abs(x).max() + 1e-9) * .5
    m = np.array(sorted(float(t) for t in r['clicks'].split())); m = m[(m > .05) & (m < len(x) / sr - .05)]
    if not len(m): continue
    e = level(x, sr); bar = np.median(e) + 12; before = found(e, bar, m, sr)
    for name, k in kept.items():
        k[r['day']] += list(found(level(nr.reduce_noise(y=x, sr=sr, stationary=name == 'steady noise'), sr), bar, m, sr)[before])
for name, k in kept.items():
    d = [np.mean(v) for v in k.values() if len(v) >= 20]; a = [q for v in k.values() if len(v) >= 20 for q in v]
    print(f'{name:24s} {len(a)} clicks, {len(d)} days | kept, days alike {np.mean(d):.3f} | all clicks in one pot {np.mean(a):.3f} | worst day {min(d):.2f}')
