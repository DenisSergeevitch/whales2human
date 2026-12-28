"""Find delays in each disjoint triplet, with no supplied click times."""
import csv
from hashlib import file_digest
from pathlib import Path
import sys
import urllib.request

import numpy as np
from scipy.signal import butter, correlate, find_peaks, sosfiltfilt
import soundfile as sf

# The four full NOAA PIFSC S08 minutes from #3322, in plan order.
FILES = {
    "1706_20170719_004046_861": "d6aa4d1a59d6a85b56dd614fe906b9cfc8798fae9b5cea145563c48f79a0dbda",
    "1706_20170719_004746_862": "97bc2bb314bdb52bc0e61d3bc82da947ebc2e7a82fb1f230b787c1cd22f238f6",
    "1706_20170719_013446_862": "4ad512795d0edbcf759d50f71643a294a83755f041ffec1e6fd03b9d5138a91e",
    "1706_20170918_202420_615": "5e23c82eb587d6612bd113d29d00ba11f96ef0d17d72d8154e8edff7efcd50c1",
}
URL = 'https://storage.googleapis.com/noaa-pifsc-bioacoustic/1706_FLAC/'
HZ = 500000
MS = 500
BAND = butter(4, [2500, 15000], 'bandpass', fs=HZ, output='sos')


def config(name):
    if '201707' in name:
        return (5, 0, 1), (3, 2, 4), -37.96, 23.771
    return (2, 4, 5), (0, 3, 1), 44.79, 27.867


def check(path):
    if not path.exists():
        urllib.request.urlretrieve(URL + path.name, path)
    with path.open('rb') as f:
        assert file_digest(f, 'sha256').hexdigest() == FILES[path.stem]
    with sf.SoundFile(path) as f:
        assert (f.channels, f.samplerate, f.frames, f.subtype) == (6, HZ, HZ*60, 'PCM_16')
        rails = np.zeros(6, dtype=int)
        power = np.zeros(6)
        for block in f.blocks(HZ, dtype='float64'):
            rails += (abs(block) >= 32767/32768).sum(axis=0)
            power += (block**2).sum(axis=0)
        print(path.stem, 'RMS', np.sqrt(power/f.frames).round(7), 'rail', rails, flush=True)
        assert np.all(power > 0)


def energy(x, width):
    s = np.r_[0., np.cumsum(x*x)]
    return np.maximum(s[width:]-s[:-width], 1e-30)


def peaks(y, left, right):
    power = energy(y, 150)
    threshold = 10*np.median(power[max(0, left-75):right-75])
    idx = find_peaks(power, height=threshold, distance=15*MS)[0]
    return [(int(i+75), power[i]) for i in idx if left <= i+75 < right]


def match(y, raw, p, a, ch, span):
    # Median over the same neighborhood for short and long comparisons.
    radius, half = 31*MS, 400
    wave = y[ch][p-radius-half:p+radius+half]
    power = energy(wave, 2*half)
    begin = radius-span
    patch = wave[begin:radius+span+2*half]
    sim = correlate(patch, a, mode='valid', method='fft')
    sim /= np.sqrt(max(a @ a, 1e-30) * power[begin:radius+span+1])
    i = int(sim.argmax())
    lag = i-span
    if sim[i] < .50 or power[radius+lag] < 10**.6*np.median(power):
        return None
    if np.max(abs(raw[p+lag-half:p+lag+half, ch])) >= 32767/32768:
        return None
    rival = max(sim[:max(0, i-250)].max(initial=-1.), sim[i+251:].max(initial=-1.))
    return lag, sim[i]-rival


def pick(y, raw, p, cfg, key):
    channels, (b, f, side), ratio, limit = cfg
    near, j, k = channels if key == 'A' else (b, f, side)
    template = y[near][p-400:p+400]
    base = energy(y[near][p-15900:p+15900], 800)
    if base[15500] < 10**.6*np.median(base) or np.max(abs(raw[p-400:p+400, near])) >= 32767/32768:
        return None
    first = match(y, raw, p, template, j, 31*MS)
    if first is None:
        return None
    second = match(y, raw, p, template, k, 31*MS if key == 'A' else 600)
    if second is None:
        return None
    l1, margin = first
    l2, other = second
    if key == 'A':
        a, c = [lag/MS/(1+((h-f)-(near-b))/ratio) for h, lag in ((j, l1), (k, l2))]
        if max(abs(a), abs(c)) > limit+.5 or abs(a-c) > .15:
            return None
        return l1, l2, (a+c)/2, min(margin, other)
    if abs(l1/MS) <= limit+.5 and abs((l2-l1/ratio)/MS) <= .10:
        return l1, l2, l1/MS, margin
    return None


def detect(path, band):
    cfg = config(path.stem)
    with sf.SoundFile(path) as f:
        for start in range(0, f.frames, 5*HZ):
            origin = max(0, start-HZ//10)
            stop = min(f.frames, start+5*HZ+HZ//10)
            f.seek(origin)
            raw = f.read(stop-origin)
            for key, channels in zip('AB', cfg[:2]):
                y = {j: sosfiltfilt(band, raw[:, j]) for j in channels}
                for p, power in peaks(y[channels[0]], start-origin, start-origin+5*HZ):
                    t = p+origin
                    if HZ//10 <= t < f.frames-HZ//10:
                        yield key, t, power, pick(y, raw, p, cfg, key)
                del y


def measure(path, band=BAND):
    rows = list(detect(path, band))
    for key in 'AB':
        candidates = sorted(((-v, t, r) for k, t, v, r in rows if k == key))
        keep = {}
        for _, t, row in candidates:
            if all(abs(t-u) >= 15*MS for u in keep):
                keep[t] = row
        n = 0
        for t, row in sorted(keep.items()):
            if row is not None:
                yield (key, t, *row)
                n += 1
        print(key, 'peaks, spaced, accepted', len(candidates), len(keep), n, flush=True)


def write(folder, name):
    path = folder / (name+'.flac')
    check(path)
    with path.with_suffix('.csv').open('w', newline='') as f:
        out = csv.writer(f)
        out.writerow(('set', 't', 'l1', 'l2', 'd', 'margin'))
        out.writerows(measure(path))


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True, exist_ok=True)
    for name in FILES:
        write(folder, name)
