"""Repeat the daily comparison offline, or rebuild the subgroup totals."""
import csv
import sys
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

import numpy as np

RULES = ('alternate', 'pooled', 'opposite', 'last')


def subsets(root):
    sums = defaultdict(lambda: np.zeros(4))
    counts = defaultdict(int)
    with (root / 'cases.csv').open() as f:
        for row in csv.DictReader(f):
            labels = ['high' if int(row['high']) else 'low']
            if int(row['separate']):
                labels.append('separate')
            for label in labels:
                key = row['file'][:7], row['file'][10:18], label
                sums[key] += [float(row[k]) for k in RULES]
                counts[key] += 1
    with (root / 'groups.csv').open('w') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['recorder', 'date', 'subset', 'cases', *RULES])
        for key in sorted(sums):
            writer.writerow([*key, counts[key], *(f'{v:.8f}' for v in sums[key])])


def report(root):
    groups = defaultdict(dict)
    for name in ('dates.csv', 'groups.csv'):
        with (root / name).open() as f:
            for row in csv.DictReader(f):
                key = row['recorder'], row.get('subset', 'all')
                if int(row['cases']):
                    groups[key][date.fromisoformat(row['date'])] = row
    print('recorder subset cases days | mean errors (alternate pooled opposite last) | gain dB')
    for (recorder, label), rows in sorted(groups.items()):
        days = sorted(rows)
        counts = np.array([int(rows[d]['cases']) for d in days])
        totals = np.array([[float(rows[d][k]) for k in RULES] for d in days])
        errors = totals / counts[:, None]
        gain = errors[:, 1] - errors[:, 0]
        print(recorder, label, counts.sum(), len(days), errors.mean(0).round(5),
              round(gain.mean(), 5))
        if label != 'all':
            continue
        draws = np.random.default_rng(373).choice(gain, (10000, len(days)))
        print('95%', np.percentile(draws.mean(1), [2.5, 97.5]).round(5))
        for size in (1, 2):
            omitted = [np.delete(gain, slice(i, i+size)).mean()
                       for i in range(len(days)-size+1)
                       if days[i+size-1]-days[i] == timedelta(days=size-1) and len(days) > size]
            if omitted:
                print('drop', size, 'range', np.round([min(omitted), max(omitted)], 5))


if __name__ == '__main__':
    directory = Path(__file__).resolve().parent
    if len(sys.argv) > 1:
        directory = Path(sys.argv[1])
        subsets(directory)
    report(directory)
