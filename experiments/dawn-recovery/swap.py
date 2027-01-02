"""Exploratory follow-up. See level-plan.md."""
from collections import Counter
import csv
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check
from run import CENTERS, LEVELS, ROOT, TIMES, decode, detect, fetch, pulse, tables


def reverse_check(x, db, shift):
    """Hold the recording fixed. Change the added pulse instead."""
    original = check.matches(x)
    y = x.copy()
    amp = (20 * 10**((db+3-shift)/10) / check.scale)**.5
    for c in check.centers:
        y[c-196:c+197] += amp * check.wave
    return len(check.matches(y) - original)


def main(cache):
    observations, levels, _ = tables()
    raw = {tuple(p[:3]): [int(v.split('/')[0]) for v in p[4:7]]
           for p in (line.split() for line in (ROOT/'result.txt').read_text().splitlines())
           if p[0].startswith(('2018-', '2019-'))}
    scores = {}
    with (ROOT/'ranges.csv').open() as f:
        for row in csv.DictReader(f):
            d, s, offset = row['date'], row['station'], row['offset']
            o = float(offset)
            a, b, c = [float(observations[s][d][t]['noise']) for t in TIMES]
            g = b - (a+c)/2
            shift = -g if o == TIMES[1] else g
            x = decode(fetch(row, cache)[0])
            background = x * 10**(shift/20)
            sham = detect(x)[0]
            if abs(background).max() >= 1 or not np.array_equal(sham, detect(background)[0]):
                print('reject', d, s, o, 'scaled peak', round(abs(background).max(), 5))
                raw.pop((d, s, str(o)))
                continue
            for level, old in zip(LEVELS[:3], raw.pop((d, s, str(o)))):
                y = background.copy()
                wave = pulse(levels[s]+level)
                for center in CENTERS:
                    y[center-196:center+197] += wave
                if abs(y).max() >= 1:
                    print('reject', d, s, o, level, 'injected peak', round(abs(y).max(), 5))
                    continue
                new = int((detect(y)[0] & ~sham).sum())
                if s == 's3' and d in ('2018-12-10', '2018-11-12') and level == 3:
                    assert reverse_check(x, levels[s], shift) == new
                    print('inverse checked', d, s, o, f'{shift:+.3f} dB', old, new)
                scores.setdefault((d, s, level), {})[o] = (old, new)
    assert not raw
    counts = Counter()
    incomplete = {d for d, s, level in scores if len(scores[d, s, level]) != 3}
    print('dates with rejections', sorted(incomplete))
    for key, times in sorted(scores.items()):
        if key[0] in incomplete:
            continue
        old, new = zip(*(times[t] for t in TIMES))
        patterns = tuple(''.join('1' if x > 16 else '0' for x in v) for v in (old, new))
        counts[patterns] += 1
        if set(patterns) & {'101', '010'}:
            print(*key, old, new)
    for (old, new), n in sorted(counts.items()):
        print(old, '->', new, n)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
