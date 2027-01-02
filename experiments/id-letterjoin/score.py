"""Retrospective alarm rates on intact and crossed spectral strings."""
from collections import defaultdict
from pathlib import Path
import math
import runpy
from statistics import mean
import sys


def alarm(a, b):
    majority = 'a' if a[:3].count('a') >= 2 else 'i'
    return majority not in b[3:5]


def evaluate(rows, rule):
    groups = defaultdict(list)
    for date, key, s, g in rows:
        if len(s) >= 5 and all(math.isfinite(x) and x >= .015 for x in g[:4]):
            groups[date, len(s)].append((sum(g[:2]), key, s))
    dates = defaultdict(list)
    for (date, _), group in sorted(groups.items()):
        group.sort()
        i = 0
        while i + 1 < len(group):
            t, _, a = group[i]
            u, _, b = group[i+1]
            i += 1
            if u <= 1.10*t:
                dates[date].append((rule(a, a)+rule(b, b), rule(a, b)+rule(b, a)))
                i += 1
    print('rule', rule.__name__, 'eligible', sum(map(len, groups.values())))
    rates = []
    total = hits = false = 0
    print('date pairs intact_alarms swapped_alarms')
    for day, pairs in dates.items():
        f, h = map(sum, zip(*pairs))
        n = len(pairs)
        print(day, n, f, h)
        total += n
        false += f
        hits += h
        rates.append((f/(2*n), h/(2*n)))
    print('pool', total, false, hits)
    f, h = map(mean, zip(*rates))
    delta = [y-x for x, y in rates]
    omit = [(sum(delta)-x)/(len(delta)-1) for x in delta]
    print('dates', len(rates), 'FPR TPR diff omit_min omit_max PPV05',
          *(f'{x:.6f}' for x in (f, h, h-f, min(omit), max(omit), h/(h+19*f))))
    print('passes', len(rates) >= 5 and total >= 100 and min(omit) > 0 and h >= .25 and f <= .05)


def boundary(a, b):
    return a[2] != b[3]


if __name__ == '__main__':
    data = runpy.run_path('experiments/spectrum-export/audit.py')['data']
    for name, rows in zip(('Dominica', 'Galapagos'), data(Path(sys.argv[1]))):
        print(name)
        evaluate(rows, alarm)
        evaluate(rows, boundary)
