"""Look for weaker energy around Pm timestamps, regardless of stereo agreement."""
from pathlib import Path
import sys

import numpy as np
from scipy import signal
from scipy.ndimage import maximum_filter1d, uniform_filter1d
import soundfile as sf

from .drifter_audio import catalog
from .drifter_pairs import markers, start


def ranks(path, bins=7):
    # Native rate. Take the peak smoothed energy in each ms, then ±3 bins by default.
    data = []
    with sf.SoundFile(path) as f:
        assert f.samplerate == 288000 and f.channels == 2
        filt = signal.butter(4, [3500, 24000], btype='bandpass', fs=f.samplerate, output='sos')
        state = np.zeros((len(filt), 2, 2))
        for raw in f.blocks(blocksize=f.samplerate):
            x, state = signal.sosfilt(filt, raw, axis=0, zi=state)
            power = uniform_filter1d(x*x, 86, axis=0)
            n = len(raw)//288
            data.append(power[:n*288].reshape(n, 288, 2).max(1))
    peak = maximum_filter1d(np.vstack(data), bins, axis=0)
    r = np.empty_like(peak)
    for i in range(0, len(peak), 1000):
        for j in range(2):
            a = peak[i:i+1000, j]
            order = np.sort(a)
            r[i:i+1000, j] = (np.searchsorted(order, a)+np.searchsorted(order, a, 'right'))/(2*len(a))
    return r


def fitted(r, ms, split):
    train, test = ms[split], ms[~split]
    offsets = np.arange(-500, 501)
    scores = np.median(r[train[:, None]+offsets], axis=0)
    # First maximize the training median, then prefer near-zero shifts and channel 1.
    delta, ch = min(((offsets[k], j) for k, j in np.argwhere(scores == scores.max())),
                    key=lambda q: (abs(q[0]), q[1], q[0]))
    def assess(d):
        return np.median(r[test+d, ch])
    return (len(train), len(test), ch+1, delta,
            *(round(float(q), 4) for q in (scores.max(), assess(0), assess(delta),
                                           max(assess(delta+k) for k in (-500, -250, 250, 500)))))


def run(folder):
    times = markers(folder/'AllDetections_wGPS.csv')
    for d, name, _, _ in catalog():
        r = ranks(folder/name)
        for q in [d, *[j for j in sorted(times) if j != d and 23 <= j <= 28 and (j < 26) == (d < 26)]]:
            ms = np.array([round(1000*(t-start(name))) for t in times[q]
                           if 1 <= t-start(name) < 118])
            if len(ms) < 10:
                print("sparse", name, d, q, len(ms))
                continue
            half = ms < 60000
            for kind, split in [('half', half), ('alternating', np.arange(len(ms)) % 2 == 0)]:
                if min(split.sum(), (~split).sum()) >= 5:
                    print(kind, name, d, q, *fitted(r, ms, split), flush=True)


def wide(folder):
    times = markers(folder/'AllDetections_wGPS.csv')
    for d, name, _, _ in catalog():
        ms = np.array([round(1000*(t-start(name))) for t in times[d]
                       if 11 <= t-start(name) < 108])
        if len(ms) < 10:
            print("sparse", name, d, len(ms))
            continue
        r = ranks(folder/name, 5)
        fit, test = np.split(ms, [len(ms)//2])
        for ch in [0, 1]:
            offsets = np.arange(-10000, 10001)
            scores = np.median(r[fit[:, None]+offsets, ch], axis=0)
            delta = min(offsets[scores == max(scores)], key=lambda d: (abs(d), d))
            def value(k):
                return np.median(r[test+k, ch])
            print("wide", name, d, ch+1, len(ms), delta,
                  *(round(float(q), 4) for q in (max(scores), value(0), value(delta),
                          max(value(delta+k) for k in (-500, -250, 250, 500)))), flush=True)


if __name__ == '__main__':
    (wide if '--wide' in sys.argv else run)(Path(sys.argv[1]))
