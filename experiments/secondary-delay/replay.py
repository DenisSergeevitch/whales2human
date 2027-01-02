"""Reproduce the weekly comparisons from the small daily table."""
import csv
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

import numpy as np


def report(sensor, weeks):
    rows = [weeks[w] for w in sorted(weeks) if weeks[w]['pairs']]
    print(sensor, len(rows), 'weeks', sum(rows, Counter()))
    if not rows:
        return
    rates = np.array([[100*r[k]/r['pairs'] for k in
                       ('latest', 'stale', 'mirror_latest', 'mirror_stale', 'fixed')]
                      for r in rows])
    gain = rates[:, 0] - rates[:, 1]
    draws = np.random.default_rng(8144).choice(gain, (10000, len(rows)))
    limits = np.percentile(draws.mean(axis=1), [2.5, 97.5])
    print('latest stale mirror_latest mirror_stale fixed (%)', rates.mean(axis=0))
    print('gain (points)', gain.mean(), '95%', limits)
    if len(rows) > 1:
        omit = (gain.sum()-gain)/(len(rows)-1)
        print('omit one', omit.min(), omit.max())
        # Additional sensitivity after seeing the seven-pair week.
        for which in (min, max):
            index = which(range(len(rows)), key=lambda j: rows[j]['pairs'])
            reduced = np.delete(gain, index)
            draws = np.random.default_rng(8144).choice(reduced, (10000, len(reduced)))
            print('post hoc, omit', rows[index]['pairs'], 'pairs:', reduced.mean(),
                  np.percentile(draws.mean(axis=1), [2.5, 97.5]))
    print('mirror gain', (rates[:, 2]-rates[:, 3]).mean(),
          'vs fixed', (rates[:, 0]-rates[:, 4]).mean())
    separate = [100*(r['sep_latest']-r['sep_stale'])/r['separate']
                for r in rows if r['separate']]
    print('nonoverlap gain', np.mean(separate))


if __name__ == '__main__':
    groups = defaultdict(lambda: defaultdict(Counter))
    with Path(__file__).with_name('dates.csv').open() as f:
        for row in csv.DictReader(f):
            sensor = row.pop('recorder')
            week = date.fromisoformat(row.pop('date')).isocalendar()[:2]
            c = Counter({k: int(v) for k, v in row.items()})
            assert c['marks'] == c['edge'] + c['no_history'] + c['clipped'] + c['issued']
            assert c['issued'] == c['absent'] + c['early'] + c['target_clip'] + c['pairs']
            groups[sensor][week].update(c)
    for sensor, weeks in groups.items():
        report(sensor, weeks)
