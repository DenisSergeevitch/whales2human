"""Within-clip lead and energy. Run from the repo root. Prints all cases."""
from collections import Counter
import csv
from decimal import Decimal as D
import hashlib
from pathlib import Path
import sys
import wave

import numpy as np
from scipy.signal import butter, sosfilt

FS = 120000
SOS = butter(4, [3000, 18000], btype='bandpass', fs=FS, output='sos')
PINS = {
    'S19A/retag.csv': '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
    'S01/sperm-whale-dialogues.csv': '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2',
    'experiments/recipient/wham.csv': '174da5e37dd2e53d43c804602d2522ee46a1c7b1fb1aa88a8c4013bc96cdf3a0'
}


def records(root, name):
    path = root / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != PINS[name]:
        raise ValueError(name)
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def groups(root):
    h = hashlib.sha256()
    for i in range(1, 1502):
        h.update(hashlib.sha256((root/'S07'/f'{i}.wav').read_bytes()).digest())
    if h.hexdigest() != '69315b65931c9075e6c6fc0040f745825bfaf19fcbe0377202300ec74f7571ea':
        raise ValueError('S07 release')
    def key(r):
        return r['REC'], D(r['TsTo']), int(r['Whale'])
    exact = Counter(map(key, records(root, 'S01/sperm-whale-dialogues.csv')))
    wearer, other = {}, []
    for i, r in enumerate(records(root, 'S19A/retag.csv'), 1):
        if r['Tag'] != 'sw061b':
            continue
        times = [D(r['TsTo'])]
        for j in range(1, min(41, int(r['nClicks']))):
            d = D(r[f'ICI{j}'] or '0')
            if d <= 0:
                break
            times.append(times[-1]+d)
        if r['Focal'] == '1.0':
            if r['codaNUM2018'] in wearer or r['Whale'] != '1':
                raise ValueError(i)
            wearer[r['codaNUM2018']] = i, times, int(exact[key(r)] == 1)
        elif r['Focal'] == '0.0':
            other.extend(times)
    links = records(Path('.'), 'experiments/recipient/wham.csv')
    chosen, flow = {}, Counter()
    for c in sorted(links, key=lambda x: int(x['clip'])):
        if c['spectral_ids'] not in wearer:
            flow['no_single_wearer'] += 1
            continue
        row, times, match = wearer[c['spectral_ids']]
        start = D(c['start_s'])
        if len(times) < 3 or start > times[0]-D('.02') or D(c['end_s']) < times[2]+D('.02'):
            flow['short'] += 1
            continue
        if any(times[0]-D('.02') <= t <= times[2]+D('.02') for t in other):
            flow['competing'] += 1
            continue
        g = int(c['group'])
        if g in chosen:
            flow['alternate'] += 1
            continue
        offsets = [round((t-start)*FS) for t in times[:3]]
        chosen[g] = int(c['clip']), row, match, offsets
    print('files', len(links), 'groups', len(set(x['group'] for x in links)),
          'eligible', len(chosen), 'excluded files', dict(flow))
    return sorted(chosen.items())


def lag(x):
    coeff = []
    for k in range(-12, 13):
        left = x[max(0, -k):120-max(0, k), 0]
        right = x[max(0, k):120-max(0, -k), 1]
        scale = np.linalg.norm(left)*np.linalg.norm(right)
        if not scale:
            return 0
        coeff.append((left @ right)/scale)
    return coeff.index(max(coeff))-12 if coeff.count(max(coeff)) == 1 else 0


def forecast(raw, offsets):
    filtered = sosfilt(SOS, raw, axis=0)
    a, b = [lag(filtered[i:i+120]) for i in offsets[:2]]
    step = .5*np.sign(a) if a*b > 0 else 0.
    pieces = np.array([raw[i:i+240] for i in offsets])
    energy = (pieces*pieces).sum(1)
    if np.any(energy <= 0):
        return
    level = 10*np.log10(energy[:, 0]/energy[:, 1])
    clipped = (pieces == -32768).any() or (pieces == 32767).any()
    return a, b, level[1], level[2], step, int(clipped)


def run(root):
    matches, scores = 0, []
    selected = groups(root)
    print('group clip row S01 offsets lag1 lag2 B2 B3 step full_scale loss0 loss1')
    for g, (clip, row, exact, offsets) in selected:
        with wave.open(str(root/'S07'/f'{clip}.wav')) as w:
            if (w.getframerate(), w.getnchannels(), w.getsampwidth()) != (FS, 2, 2):
                raise ValueError(clip)
            raw = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, 2).astype(float)
        if min(np.diff(offsets)) <= 240 or offsets[0] < 2400 or len(raw) < offsets[2]+2400:
            print('invalid windows', clip)
            continue
        result = forecast(raw, offsets)
        if result is None:
            print('zero energy', clip)
            continue
        a, b, x, y, step, clipped = result
        if not np.allclose(forecast(raw[:, ::-1], offsets), [-a, -b, -x, -y, -step, clipped],
                           rtol=0, atol=1e-10):
            raise ValueError('swap check', clip)
        matches += exact
        scores.append((x-y, step, clipped))
        print(g, clip, row, exact, *offsets, a, b, f'{x:.6f} {y:.6f}', step, clipped,
              f'{abs(x-y):.6f} {abs(x-y+step):.6f}')
    errors, shifts, clipped = np.array(scores).T
    print('scored', len(errors), 'S01', matches, 'swaps passed', len(scores))
    for name, keep in [('all', clipped >= 0), ('no clipping', clipped == 0), ('changed', shifts != 0)]:
        if not keep.any():
            print(name, 0)
            continue
        e, z = errors[keep], shifts[keep]
        gain = abs(e)-abs(e+z)
        print(name, keep.sum(), 'persist/lead/reverse MAE',
              *[round(abs(e+m*z).mean(), 7) for m in (0, 1, -1)],
              'wins/losses', (gain > 0).sum(), (gain < 0).sum())
        if name == 'all':
            loo = (gain.sum()-gain)/(len(gain)-1)
            null = [abs(e+np.roll(z, k)).mean() for k in range(1, len(z))]
            print('gain range', loo.min(), loo.max(), 'shifts beaten',
                  sum(s > abs(e+z).mean()+1e-12 for s in null), '/', len(null))


if __name__ == '__main__':
    run(Path(sys.argv[1]))
