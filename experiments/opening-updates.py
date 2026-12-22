"""Recount archived date summaries. Run with Python 3.11 or later."""
import csv
import hashlib
import math
import statistics
from collections import defaultdict
from datetime import date
from pathlib import Path


def summarize(label, data):
    counts, left, right = zip(*data)
    if label.startswith('G5a omitted'):
        print(f'{label}   {len(left)} refits, {min(counts)} to {max(counts)} targets each,'
              f'   range [{min(left):+.6f}, {max(left):+.6f}]')
        return
    if 'RMSE' in label:
        # Each stored value is already a root mean squared error for a date.
        def combine(values):
            return math.sqrt(statistics.mean(x*x for x in values))
    else:
        combine = statistics.mean
    a, b = combine(left), combine(right)
    diffs = [x-y for x, y in zip(left, right)]
    score = f'{a:.6f} - ({b:.6f}) = {a-b:+.6f}'
    if label.startswith('G5a') or label == 'G3b tempo-rhythm bits':
        score = f'paired difference {a:+.6f}'
    print(f'{label}   n={sum(counts)}   {score}'
          f'   positive on {sum(d > 0 for d in diffs)}/{len(diffs)}'
          f'   range [{min(diffs):+.6f}, {max(diffs):+.6f}]')
    if label == 'G3b tempo-rhythm bits' or label == 'G5a main context-first ms':
        print(f'  pooled difference {statistics.fmean(diffs, weights=counts):+.6f}')
    if label.startswith('G3j follow-up'):
        print(f'  pair-weighted long share {statistics.fmean(left, weights=counts):.6f}')


def main():
    source = Path(__file__).with_suffix('.csv')
    if hashlib.sha256(source.read_bytes().replace(b'\\r\\n', b'\\n')).hexdigest() != 'e3736ec6b1c5ea0f14dd9e3d8774200d67f64def74c0bd149c1a545223fe8ce2':
        raise ValueError('Check the version of the date summary')
    groups = defaultdict(dict)
    with source.open(newline='', encoding='utf-8') as stream:
        for row in csv.DictReader(stream):
            group = groups[row['comparison']]
            day = date.fromisoformat(row['date'])
            n, a, b = int(row['n']), float(row['left']), float(row['right'])
            if day in group or n <= 0 or not all(map(math.isfinite, (a, b))):
                raise ValueError(row)
            group[day] = n, a, b
    group = groups['G3d refreshed-corrected log points']
    delta = statistics.mean(a-b for _, a, b in group.values())
    if len(group) != 9 or sum(n for n, _, _ in group.values()) != 487:
        raise ValueError('Unexpected coverage')
    if not math.isclose(delta, -0.18421946756323457, abs_tol=1e-6):
        raise ValueError('Disagreement with archived primary comparison')
    for label, by_day in groups.items():
        summarize(label, by_day.values())


if __name__ == '__main__':
    main()
