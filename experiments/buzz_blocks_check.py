"""Independent arithmetic from --cases. Print one compact CSV row per comparison."""
import csv
import json
import math
import sys
from collections import Counter, defaultdict
from itertools import product
from statistics import mean

DAYS = ('Gulf', 'April', 'May')


def close(x, y):
    assert abs(x-y) < 1e-11, (x, y)


def check(rows, output):
    forecasts, runs = defaultdict(list), []
    for line in rows:
        if line.startswith('case '):
            fields = line.split()
            forecasts[int(fields[1]), fields[2]].append(fields[3:])
        elif line.startswith('pass '):
            runs.append(json.loads(line[5:]))
    assert [r['n'] for r in runs] == list(range(1, 301))
    writer = csv.writer(output, lineterminator='\n')
    writer.writerow(['pass', 'phase_s', 'model', 'scored', 'double', 'marked', 'turns', 'hits',
                     'base', 'with_mark', 'saving', 'Gulf', 'April', 'May', 'strict', 'omit_2728',
                     'universal', 'min_drop_date', 'max_drop_date', 'support', 'verdict'])
    support = defaultdict(Counter)
    peaks = defaultdict(set)
    for run in runs:
        n = run['n']
        base, new, strict, less = [], [], [], []
        total = Counter()
        for day, s in zip(DAYS, run['dates'], strict=True):
            assert s['day'] == day
            times = {}
            errors = []
            counts = Counter()
            for who, second, label, cross, extreme, marks, p, updated, later in forecasts[n, day]:
                t, y, z, prob = int(second), int(label), int(marks), float(p)
                assert t % 300 == run['phase'] and t-times.get(who, -300) >= 300
                times[who] = t
                if z == 2:
                    assert updated == '-'
                    counts['double'] += 1
                    continue
                odds = prob/(1-prob)*(1.5 if z else 1)
                q = odds/(1+odds)
                close(q, float(updated))
                errors.append(((prob-y)**2, (q-y)**2, (prob-q)*(prob+q-2*int(cross)),
                               (prob-q)*(prob+q-2*y) if day != 'May' or abs(t-2728) >= 300 else None))
                counts.update(used=1, marked=z, turns=y, hits=y*z)
                if y:
                    peaks[day].add((who, extreme))
            for k in ('used', 'marked', 'turns', 'hits'):
                assert counts[k] == s[k]
            if n % 3 == 1:
                support[day][counts['marked'], int(counts['hits'] > 0)] += 1
            total.update(counts)
            a, b, c, d = zip(*errors)
            base.append(mean(a))
            new.append(mean(b))
            strict.append(mean(c))
            if any(v is not None for v in d):
                less.append(mean(v for v in d if v is not None))
            close(mean(a), s['base'])
            close(mean(b), s['cue'])
        save = [a-b for a, b in zip(base, new)]
        close(mean(save), run['gain'])
        close(mean(strict), run['strict'])
        drop = run['drop'].values()
        writer.writerow([n, run['phase'], run['model'],
                         *(total[k] for k in ('used', 'double', 'marked', 'turns', 'hits')),
                         *(f'{v:.9f}' for v in (mean(base), mean(new), mean(save), *save,
                                                 mean(strict), mean(less), run['uniform'], min(drop), max(drop))),
                         int(run['support']), run['result']])

    eligible = 0
    for combo in product(*(c.items() for c in support.values())):
        counts, weights = zip(*combo)
        marked, dates = map(sum, zip(*counts))
        if marked >= 10 and dates >= 2:
            eligible += math.prod(weights)
    print('peaks', {d: len(peaks[d]) for d in DAYS}, 'support with independent phases',
          eligible, 'of', math.prod(c.total() for c in support.values()), file=sys.stderr)


if __name__ == '__main__':
    check(sys.stdin, sys.stdout)
