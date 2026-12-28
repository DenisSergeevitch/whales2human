"""After scoring, test whether an omitted click retains a distinctive pulse interval."""
from itertools import permutations
from pathlib import Path
import sys

import numpy as np
from scipy.signal import hilbert
from scipy.signal.windows import tukey
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as s


def curves(raw, centers):
    ix = centers[:, None] + np.arange(-500, 5500)
    if ix.min() < 0 or ix.max() >= len(raw):
        raise ValueError('incomplete')
    x = raw[ix, np.arange(6)[:, None]].astype(float)
    if np.max(abs(x)) >= 32767:
        raise ValueError('clipped')
    hz = np.fft.rfftfreq(16384, 1/s.RATE)
    power = abs(np.fft.rfft(x*tukey(6000, .20), 16384))**2
    power[:, (hz < 3000) | (hz > 15000)] = 0
    ac = np.fft.irfft(power)[:, :6001]
    return (ac/ac[:, :1]).reshape(2, 3, 6001).mean(axis=1)


def peaks(traces, ids):
    one = np.mean([traces[t] for t in ids], axis=0)
    envelope = abs(hilbert(np.pad(one, [(0, 0), (1000, 1000)]), axis=1))
    return np.argmax(envelope[:, 2250:4251], axis=1) + 1250


def matches(pair, reference):
    return int(np.ptp(np.concatenate([pair, reference])) <= 50)


def run(folder):
    _, p = s.m.parent(folder)
    name = s.m.TARGET
    low = s.paired(folder, name, 'low', p)[0]
    w, = [v for v in p.scan(low) if v.time == 57]
    centers = s.centers(folder, name, sum(w.groups, []))
    origin = 56*s.RATE
    with sf.SoundFile(s.m.download(folder, name+'.flac')) as f:
        f.seek(origin)
        raw = f.read(dtype='int16')
    traces = {t: curves(raw, loc-origin) for t, loc in centers.items()}
    groups = [[x.t for x, _ in g] for g in w.groups]
    held = []
    decisions = []
    for i, ids in enumerate(groups):
        k, = set(ids) & s.PIVOTS
        held.append(k)
        for t in ids:
            refs = [peaks(traces, [u for u in g if u != t]) for g in groups]
            value = peaks(traces, [t])
            hits = [matches(value, ref) for ref in refs]
            print('group', i+1, t/s.RATE, 'click', value/s.MS, 'others', refs[i]/s.MS, 'hits', hits)
            decisions.append([hits[i], sum(hits)-hits[i], hits[i] and sum(hits) == 1])
    print('own, rivals, unique', np.sum(decisions, axis=0))
    refs = [peaks(traces, [u for u in g if u not in held]) for g in groups]
    clicks = [peaks(traces, [t]) for t in held]
    matrix = np.array([[matches(v, r) for r in refs] for v in clicks])
    print('pivots', np.array(clicks)/s.MS, 'references', np.array(refs)/s.MS, 'match', matrix)
    for perm in permutations(range(3)):
        print('assignment', perm, sum(int(matrix[i, j]) for i, j in enumerate(perm)))


if __name__ == '__main__':
    run(Path(sys.argv[1]).resolve())
