"""Recompute the frozen decision using only daily counts and NumPy."""

import csv
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

import numpy as np


def summarize(rows):
    groups = defaultdict(Counter)
    for row in rows:
        week = date.fromisoformat(row['date']).isocalendar()[:2]
        groups[week].update({k: int(v) for k, v in row.items() if k not in ('date', 'recorder')})
    weeks = [groups[w] for w in sorted(groups) if groups[w]['cases']]
    totals = sum(groups.values(), Counter())
    print('totals', dict(totals))
    rates = np.array(
        [
            [100 * w[k] / w['cases'] for k in ('old', 'repeat', 'restart', 'minus', 'plus')]
            for w in weeks
        ]
    )
    if len(weeks) < 2:
        return False, False, False
    delta = rates[:, 0] - rates[:, 1]
    draws = np.random.default_rng(373).choice(delta, (10000, len(delta)))
    lo, hi = np.percentile(draws.mean(axis=1), [2.5, 97.5])
    drop = (delta.sum() - delta) / (len(delta) - 1)
    means = rates.mean(axis=0)
    print('weeks', len(weeks), 'old repeat restart minus plus %', means.round(3))
    print(
        'gain, interval, omissions (pp)', np.round([delta.mean(), lo, hi, min(drop), max(drop)], 3)
    )
    for key, week in sorted(groups.items()):
        if week['cases']:
            print(
                key,
                week['cases'],
                week['old'],
                week['repeat'],
                round(100 * (week['old'] - week['repeat']) / week['cases'], 3),
            )
    guards = []
    for s in ('first', 'second', 'disjoint'):
        values = [100 * (w[s + '_old'] - w[s + '_repeat']) / w[s] for w in weeks if w[s]]
        guards.append(np.mean(values) if values else np.nan)
        print(s, 'cases', totals[s], 'weeks', len(values), 'gain', round(guards[-1], 3))
    enough = (
        totals['cases'] >= 100 and len(weeks) >= 6 and min(totals['first'], totals['second']) >= 20
    )
    support = (
        delta.mean() >= 5
        and lo > 0
        and min(drop) > 0
        and all(g > 0 for g in guards)
        and means[0] > max(means[2:])
    )
    return enough, support, hi < 5


if __name__ == '__main__':
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name('dates.csv')
    with path.open() as f:
        data = list(csv.DictReader(f))
    results = []
    for sensor in ('373', '508'):
        print('AMAR' + sensor)
        results.append(summarize([r for r in data if r['recorder'] == sensor]))
    coverage, passes, retired = zip(*results)
    if all(coverage) and all(passes):
        print('SUPPORTED')
    elif all(coverage) and any(retired):
        print('RETIRED')
    else:
        print('INCONCLUSIVE')
