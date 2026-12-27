"""Independent recount by sinusoidal projections, order statistics and range queries."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import rank_filter

HERE = Path(__file__).resolve().parent
ANGLES = np.outer(np.arange(16), np.arange(4, 8)) * (2*np.pi / 16)
BASIS = np.hstack((np.cos(ANGLES), np.sin(ANGLES)))


def detect(samples):
    projections = samples @ BASIS
    raw = 10*np.log10(np.clip((projections**2).sum(axis=1), 1e-24, None))
    noise = np.zeros_like(raw)
    for i in range(1000, len(raw), 500):
        noise[i:i+500] = np.median(raw[i-1000:i])
    above = raw - noise
    second = rank_filter(raw, -2, size=101)
    k = np.arange(len(raw))
    valid = (k >= 1050) & (k+50 < len(raw)) & (raw > second)
    return np.where(valid & (above >= 9))[0], np.where(valid & (above >= 6))[0], above, noise


def recount(path, counts):
    samples, rate = sf.read(path, frames=960000, dtype='int32')
    assert rate == 8000 and samples.shape == (960000,)
    x = samples.reshape(60000, 16) / 2**31
    marks, weak, level, noise = detect(x)
    counts['files'] += 1
    counts['marks'] += len(marks)
    fades, controls = [], []
    checked = False
    for j in range(3, len(marks)):
        counts['quartets'] += 1
        group = marks[j-3:j+1]
        t = int(group[-1])
        if abs(x[group[0]:t+51]).max() >= .98:
            counts['clipped'] += 1
            continue
        steps = np.diff(group)
        spread = steps.max() / steps.min()
        if spread > 1.25 or steps.min() < 175 or steps.max() > 500:
            counts['irregular'] += 1
            continue
        period = int(np.median(steps))
        if t+50+(period*115+99)//100 > 59999:
            counts['edge'] += 1
            continue
        fade = np.mean(level[group[:-1]]) >= level[t]+3
        counts['fade' if fade else 'control'] += 1
        if not checked:
            # Cut the signal at the first eligible decision of each file.
            past, _, prior, _ = detect(x[:t+51])
            np.testing.assert_array_equal(past, marks[:j+1])
            np.testing.assert_allclose(prior[group], level[group], atol=1e-9, rtol=0)
            checked = True
        def absent(train):
            start = t+(85*period+99)//100
            stop = t+(115*period)//100
            return int(np.searchsorted(train, start) == np.searchsorted(train, stop, side='right'))
        (fades if fade else controls).append((t, period, spread <= 1.10, absent(marks), absent(weak)))
    counts['cutoffs'] += int(checked)
    used = set()
    for a, p, even, f, fw in fades:
        choices = []
        for b, q, other, c, cw in controls:
            if b in used or other != even or abs(b-a) < 2500:
                continue
            difference = abs(level[a]-level[b])
            if difference <= 1.5 and abs(noise[a]-noise[b]) <= 3 and max(p,q)/min(p,q) <= 1.15:
                choices.append((difference, abs(p-q), abs(b-a), b, c, cw))
        if choices:
            diff, _, _, b, c, cw = min(choices)
            used.add(b)
            counts['main'] += 1
            counts['weak'] += 1
            counts['main_a'] += f
            counts['main_b'] += c
            counts['weak_a'] += fw
            counts['weak_b'] += cw
            if diff <= .5:
                counts['tight'] += 1
                counts['tight_a'] += f
                counts['tight_b'] += c
            yield (path.name, a, b), (f, c, fw, cw)


def check(folder, extra):
    groups = defaultdict(Counter)
    with (folder / 'pairs.csv').open() as stream:
        expected = {(r['file'], int(r['a_d']), int(r['b_d'])):
                    tuple(int(r[k]) for k in ('a9', 'b9', 'a6', 'b6'))
                    for r in csv.DictReader(stream)}
    n = len(expected)
    for line in (HERE / ('extra.sha256' if extra else 'audio.sha256')).read_text().splitlines():
        digest, name = line.split()
        path = folder / name
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
        day = name.split('.')[2][:8]
        for key, flags in recount(path, groups[day]):
            assert expected.pop(key) == flags
    assert not expected
    print(n, 'pairs matched, cutoff checked in', sum(c['cutoffs'] for c in groups.values()), 'files')
    weeks = defaultdict(Counter)
    with (folder / 'dates.csv').open() as stream:
        for r in csv.DictReader(stream):
            day = r.pop('day')
            week = datetime.strptime(day, '%Y%m%d').isocalendar()[:2]
            assert r.pop('week') == '%d-W%02d' % week
            for key, value in r.items():
                assert groups[day][key] == int(value), (day, key)
            weeks[day < '20160901', week].update(groups.pop(day))
    assert not groups
    for first in (True, False):
        for key in ('main', 'weak', 'tight'):
            contrasts = [(v[key+'_a']-v[key+'_b'])/v[key] for (part, _), v in weeks.items()
                         if part == first and v[key]]
            if contrasts:
                print('deployment', (383 if first else 505) if extra else (373 if first else 508), key, round(100*sum(contrasts)/len(contrasts), 5))


if __name__ == '__main__':
    if not __debug__:
        sys.exit('Checks require assertions')
    check(Path(sys.argv[1]), '--extra' in sys.argv)
