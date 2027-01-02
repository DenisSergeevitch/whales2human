"""T-3376. One bit per scheduled placement, leftmost is slot zero."""
import csv
import hashlib
from pathlib import Path
import sys

import numpy as np
import soundfile as sf
from scipy.signal import butter, find_peaks, sosfilt

HERE = Path(__file__).resolve().parent
SOS = butter(4, [4000, 20000], 'bandpass', fs=200000, output='sos')
I = np.arange(100)
START = 200000 + 56000 * I + (37 * I) % 100


def energy(filtered):
    power = np.square(filtered.reshape(-1, 100)).mean(axis=1)
    return np.convolve(power, [.25, .5, .25], 'same')


def template(x):
    q = 2000 + np.argmax(energy(sosfilt(SOS, x))[2000:238000])
    c = 100 * q + 50
    pulse = x[c-1000:c+1000] * np.hanning(2000)
    e = energy(sosfilt(SOS, np.pad(pulse, (0, 2000))))
    print(f'centre {c}, j {e.argmax()}, P {e.max():.10g}', file=sys.stderr)
    return pulse, e.argmax(), e.max()


def masks(y, background, targets, local=False):
    hits, above = [], []
    for origin in (0, 50):
        e = energy(y[origin:origin+6000000])
        if local:  # Exploratory crossover only
            med = np.median(e.reshape(-1, 4000), axis=1)
            centres = 2000 + 4000 * np.arange(len(med))
            background = np.interp(np.arange(len(e)), centres, med) + 1e-20
        ratio = e / background
        peak, _ = find_peaks(ratio, height=10**1.4, distance=60)
        for bins, result in [(peak, hits), (np.flatnonzero(ratio >= 10**1.4), above)]:
            centres = origin + 100 * bins + 50
            left = np.searchsorted(centres, targets - 250)
            right = np.searchsorted(centres, targets + 250, side='right')
            result.append(''.join(np.where(right > left, '1', '0')))
    return hits + above


def score(x, donor, local=False):
    pulse, j, power = donor
    raw = sosfilt(SOS, x)
    background = np.median(energy(raw[:6000000])) + 1e-20
    targets = START + 100 * j + 50
    flags = [int(np.max(abs(x)) >= .98)]
    bits = masks(raw, background, targets, local)[:2]
    for level in (14, 20):
        mix = x.copy()
        add = pulse * np.sqrt(background * 10**(level / 10) / power)
        for s in START:
            mix[s:s+2000] += add
        flags.append(int(np.max(abs(mix)) >= .98))
        bits.extend(masks(sosfilt(SOS, mix), background, targets, local))
    return flags + bits


def main(folder):
    pins = {}
    for line in (HERE / 'prefixes.sha256').read_text().splitlines():
        digest, name = line.split()
        path = folder / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(name)
        pins[name] = path
    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow('panel site date raw98 weak98 strong98 raw0 raw50 w0 w50 '
                 'above_w0 above_w50 s0 s50 above_s0 above_s50'.split())
    donors = {}
    for row in csv.DictReader((HERE / 'files.csv').open()):
        panel = row['panel']
        donor = row['role'] == 'donor'
        n = 24000000 if donor else 6000050
        x, sr = sf.read(pins[Path(row['object']).name], frames=n)
        if x.shape != (n,) or sr != 200000:
            raise ValueError(row['object'])
        if donor:
            donors[panel] = template(x)
        else:
            out.writerow([panel, row['site'], row['date']] + score(x, donors[panel]))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
