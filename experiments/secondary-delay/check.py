"""Independent T-3579 recount from signed PCM. Run after score.py."""
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import rank_filter

ANGLES = np.outer(np.arange(16), np.arange(4, 8)) * (np.pi/8)
BASIS = np.hstack((np.cos(ANGLES), np.sin(ANGLES)))


def detect(pcm):
    energy = np.square(pcm @ BASIS).sum(axis=1)
    level = 10*np.log10(np.clip(energy, 1e-24, None))
    runner_up = rank_filter(level, -2, size=101)
    above = np.zeros(len(level), dtype=bool)
    for i in range(1000, len(level), 500):
        above[i:i+500] = level[i:i+500] >= np.median(level[i-1000:i]) + 9
    peaks = (np.flatnonzero((above & (level > runner_up))[1050:-50]) + 1050).tolist()
    return peaks, level


def recount(path, totals, cases):
    sound, rate = sf.read(path, frames=960000, dtype='int32')
    assert rate == 8000 and sound.shape == (960000,)
    frames = sound.reshape(60000, 16) / 2**31
    peaks, level = detect(frames)

    def clips(t):
        return abs(frames[t-50:t+51]).max() >= .98

    def lag(t, sign):
        if t is not None:
            return max(range(10, 41), key=lambda h: level[t+sign*h])

    totals.update(files=1, marks=len(peaks))
    histogram = Counter()
    cursor = 0
    used = set()
    cut = None
    for p, now in enumerate(peaks):
        if now > 59449:
            totals['edge'] += 1
            continue
        if now-peaks[0] < 5000:
            totals['no_history'] += 1
            continue
        while now-peaks[cursor+1] >= 5000:
            cursor += 1
        old = peaks[cursor]
        if clips(old) or clips(now):
            totals['clipped'] += 1
            continue
        totals['issued'] += 1
        if cut is None:
            cut = now+51
            early, levels = detect(frames[:cut])
            assert early == peaks[:p+1]
            for t in (now, old):
                for s in (-1, 1):
                    assert lag(t, s) == max(range(10, 41), key=lambda h: levels[t+s*h])
        end = peaks[p+1] if p+1 < len(peaks) else 60000
        separate = 0
        if end-now > 500:
            end = None
            state = 'absent'
        elif end-now <= 174:
            state = 'early'
        elif clips(end):
            state = 'target_clip'
        else:
            state = 'pairs'
            histogram[lag(end, 1)] += 1
            if now not in used:
                used.add(end)
                separate = 1
                totals['separate'] += 1
            for sign, prefix in [(1, ''), (-1, 'mirror_')]:
                target = lag(end, sign)
                for source, rule in [(old, 'stale'), (now, 'latest')]:
                    if target-2 <= lag(source, sign) <= target+2:
                        totals[prefix+rule] += 1
                        if separate and sign == 1:
                            totals['sep_'+rule] += 1
        totals[state] += 1
        expected = [path.name, old, now, end, state]
        expected.extend(lag(t, s) for s in (1, -1) for t in (old, now, end))
        expected.append(separate)
        actual = next(cases)
        assert actual == ['' if v is None else str(v) for v in expected], (actual, expected)
    totals['fixed'] += max(sum(histogram[h] for h in range(g-2, g+3)) for g in range(10, 41))
    return int(cut is not None)


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    counts = defaultdict(Counter)
    cuts = 0
    with (folder / 'cases.csv').open() as f:
        rows = csv.reader(f)
        next(rows)
        with Path(__file__).with_name('inputs.csv').open() as m:
            for entry in csv.DictReader(m):
                name = entry['file']
                cuts += recount(folder / name, counts[name[:7], name[10:18]], rows)
        assert next(rows, None) is None
    with (folder / 'dates.csv').open() as f:
        for row in csv.DictReader(f):
            day = row.pop('recorder'), row.pop('date')
            assert counts.pop(day) == Counter({k: int(v) for k, v in row.items()}), day
    assert not counts
    print('All forecasts and daily counts agree. Prefix checks:', cuts)
