"""Recount pulses directly with the parent filters and separate peak matching."""
from collections import Counter
import csv
import hashlib
from pathlib import Path
import subprocess
import sys

import numpy as np
from scipy.signal import find_peaks

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / 'twilight'))
from listen import FS, SA, SB, env

# Fixed values published by run.py. Recompute the waveform and hit counts.
db = {'s3': -57.62, 's6': -56.97, 's9': -56.215}
centers = [round(FS * (3+2*j)/12) for j in range(24)]
t = np.linspace(-196/FS, 196/FS, 393)
wave = np.exp(-5e7*t*t)*np.cos(20000*np.pi*t)
ref = np.pad(wave, (9853, 9354))
scale = max(np.convolve(env(SA, ref), [1, 1, 1]))/3


def matches(track):
    a = env(SA, track)
    b = env(SB, track)
    a /= np.median(a)
    b /= np.median(b)
    peaks = find_peaks(np.convolve(a, [1, 1, 1], 'same'), height=60, distance=120)[0]
    hits = set()
    for k in peaks:
        sl = slice(max(k-3, 0), k+4)
        if max(a[sl]) <= max(b[sl]):
            continue
        for j, c in enumerate(centers):
            if abs(k*98 + 49 - c)*500 <= FS:
                hits.add(j)
    return hits


def main(folder):
    reported = {tuple(x[:3]): x[3:] for x in
                (line.split() for line in (here/'result.txt').read_text().splitlines())
                if x[0].startswith(('2018-', '2019-'))}
    counts = Counter()
    with (here/'ranges.csv').open() as f:
        for r in csv.DictReader(f):
            key = r['date'], r['station'], str(float(r['offset']))
            data = (folder/('_'.join(key)+'.bin')).read_bytes()
            assert hashlib.sha256(data).hexdigest() == r['sha256']
            raw = subprocess.check_output(
                ['ffmpeg', '-loglevel', 'quiet', '-f', 'flac', '-i', '-', '-f', 'f32le', '-'],
                input=data[:4]+b'\x80'+data[5:42]+data[65536:])
            x = np.frombuffer(raw, '<f4').astype(float)[39473:]
            sham = matches(x)
            row = [str(len(sham))]
            for level in (-3, 0, 3, 9):
                y = x.copy()
                for c in centers:
                    y[c-196:c+197] += wave*(20*10**((db[r['station']]+level)/10)/scale)**.5
                hits = matches(y) - sham
                triple = all(len(hits & set(range(j, 24, 3))) >= 6 for j in range(3))
                dense = len(hits) > 16
                row.append(f'{len(hits)}/{int(dense)}/{int(triple)}')
                if level != 9:
                    counts[key[2]] += int(dense)
            assert row == reported.pop(key), (key, row)
    assert not reported
    print('All pulse, crowd, triple and sham counts agree.', counts)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
