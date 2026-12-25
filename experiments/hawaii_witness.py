"""Reconstruct #311's strict runs and test predictions on the forward array."""
from collections import Counter
import hashlib
from itertools import combinations
from pathlib import Path
import sys

import numpy as np
from scipy import signal
import soundfile as sf

RATE = 100000
SPACING = (0, .98, 1.98)
SHIFTS = (0, -25000, 25000, -50000, 50000, -100000, 100000)


def load(path):
    # Filter with 100 ms overlapping edges, keep the central portion.
    filt = signal.butter(4, (3000, 20000), fs=500000, btype='bandpass', output='sos')
    x = np.empty((6, 60*RATE), np.float32)
    with sf.SoundFile(path) as f:
        assert (f.channels, f.samplerate, len(f)) == (6, 500000, 30000000)
        for t in range(60):
            start = max(0, t*500000-50000)
            f.seek(start)
            source = f.read((t+1)*500000+50000-start, dtype='float32')
            offset = t*500000-start
            filtered = signal.sosfiltfilt(filt, source.T)
            x[:, t*RATE:(t+1)*RATE] = filtered[:, offset:offset+500000:5]
    return x


def rear(x):
    # Sum analytic envelopes, average for 200 us, then threshold in blocks.
    energy = sum(abs(signal.hilbert(row)) for row in x[3:])
    env = np.convolve(energy, np.full(20, .05), mode='same')
    blocks = env.reshape(120, -1)
    centre = np.median(blocks, axis=1, keepdims=True)
    threshold = centre+6*1.4826*np.median(abs(blocks-centre), axis=1, keepdims=True)
    active = np.flatnonzero(blocks > threshold)
    for start in active[np.diff(active, prepend=-10000) > 2000]:
        p = int(start+env[start:start+200].argmax())
        if not 100 <= p <= len(env)-100:
            continue
        a, b = x[[3, 5], p-100:p+100].astype(float)
        cross = np.correlate(b, a, 'full')[53:346]
        j = int(cross.argmax())
        score = cross[j]/max(1e-20, np.linalg.norm(a)*np.linalg.norm(b))
        if score <= .6:
            continue
        lag = float(j-146)
        if 0 < j < len(cross)-1:
            l, m, r = cross[j-1:j+2]
            if l+r < 2*m:
                lag += .5*(l-r)/(l+r-2*m)
        yield p, lag


def trains(pulses, span):
    # Keep every passing window and every five-pulse sequence inside it.
    windows = {}
    for c in range(4, 181, 4):
        hits = [t for t, delay in pulses if c-4 <=
                np.degrees(np.arccos(np.clip(delay*1500/(RATE*span), -1, 1))) < c+4]
        for i in range(len(hits)-4):
            run = tuple(hits[i:i+5])
            gaps = np.diff(run)/RATE
            if (np.all((gaps[:3] >= .3) & (gaps[:3] <= 3)) and
                    np.all(abs(np.diff(gaps)) <= .2*gaps[:3])):
                windows.setdefault(c, set()).add(run)
    groups = []
    for c in windows:
        if not groups or c > groups[-1][-1]+8:
            groups.append([])
        groups[-1].append(c)
    return {float(np.mean(g)): sorted(set.union(*(windows[c] for c in g)))
            for g in groups}


def best(template, search):
    dots = np.correlate(search, template)
    power = np.convolve(search**2, np.ones(len(template)), 'valid')
    scores = dots/np.sqrt(np.maximum(1e-30, power*(template@template)))
    i = int(scores.argmax())
    other = scores[abs(np.arange(len(scores))-i) > 6].max()
    return i, scores[i] >= .6 and scores[i]-other >= .04


def front(x, t, slope, shift, plant=False):
    # All lags in 10 us ticks. Position zero on phone 1, phone 4 at 38.54 m.
    start = t+shift-2900
    if start < 0 or start+5800 > x.shape[1]:
        return 'edge', None
    local = x[:3, start:start+5800].astype(float)
    ref = x[3, t-100:t+100]
    peak = 2800+int(np.argmax(abs(ref)))
    template = x[3, t+peak-2930:t+peak-2870].astype(float)
    if plant:
        for i, d in enumerate(SPACING):
            j = peak + round((d-38.54)*slope)
            local[i, j-30:j+30] += template/2
    i, ok = best(template, local[0, peak-2630:peak+2630])
    if not ok:
        return 'long match', None
    lag = i-2600
    if abs(lag+38.54*slope) > 300:
        return 'long angle', None
    p = peak+lag
    wave = local[0, p-30:p+30]
    for ch, width in [(1, 75), (2, 150)]:
        k, ok = best(wave, local[ch, p-30-width:p+30+width])
        if not ok:
            return f'phone {ch+1}', None
        delay = k-width
        if abs(delay-SPACING[ch]*slope) > 10:
            return f'angle {ch+1}', None
    return 'hit', delay


def assess(x, pulses, span, verbose):
    groups = trains(pulses, span)
    delays = dict(pulses)
    runs = [(c, r) for c in groups for r in groups[c]]
    targets = sorted({t for c, r in runs for t in r})
    print(f'  span {span:g} m | groups', {c: len(g) for c, g in groups.items()},
          'unique run pulses', len(targets))
    comparisons = Counter()
    overlaps = []
    for (c, a), (d, b) in combinations(runs, 2):
        if c == d:
            continue
        if set(a) & set(b):
            comparisons['reused'] += 1
            continue
        gap = max(a[0], b[0])-min(a[-1], b[-1])
        if gap > 0:
            comparisons['apart'] += 1
        elif np.ptp(np.subtract(a, b)) <= 500:
            comparisons['copy'] += 1
        else:
            comparisons['overlap'] += 1
            overlaps.append((a, b))
        if verbose:
            print(f'  pair {c:g}/{d:g} {a[0]} {b[0]} signed gap {gap/RATE:.5f} s')
    print('  pairs', dict(comparisons))
    for shift in (*SHIFTS, 'plant'):
        planted = shift == 'plant'
        checked = {t: front(x, t, delays[t]/span, 25000 if planted else shift, planted)
                   for t in targets}
        hits = {t: k for t, (state, k) in checked.items() if state == 'hit'}
        passed = {r: np.median([hits[t] for t in r if t in hits])
                  for _, r in runs if sum(t in hits for t in r) >= 4}
        joint = sum(a in passed and b in passed and passed[a] > passed[b]
                    for a, b in overlaps)
        types = Counter(state for state, k in checked.values())
        print(f'  {shift} hits {len(hits)} edge {types["edge"]}'
              f' runs {len(passed)} joint {joint}')
        if shift == 0:
            print('  decisions', dict(types))
            for c, r in runs:
                print(f'  run {c:g}', *r, '| 1–3 delays', *(hits.get(t, '-') for t in r))


def main(folder):
    for line in Path(__file__).with_name('hawaii-witness.sha256').read_text().splitlines():
        sha, name = line.split()
        path = folder/name
        assert hashlib.sha256(path.read_bytes()).hexdigest() == sha
        x = load(path)
        pulses = list(rear(x))
        print(name, len(pulses), 'rear')
        for span in (2, 1.96):
            assess(x, pulses, span, '004146' in name)
        del x


if __name__ == '__main__':
    main(Path(sys.argv[1]))
