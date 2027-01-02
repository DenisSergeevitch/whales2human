"""Measure continuation without looking up which candidate was linked."""
from collections import defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path
from statistics import mean
import csv
import runpy
import sys

HERE = Path(__file__).resolve().parent
LIMIT = Decimal('.005')
TESTS = ('fourth', 'shared', 'equal_length', 'full')


def gaps(row, start, stop):
    for k in range(start, stop):
        try:
            v = Decimal(row[f'ICI{k}'])
        except InvalidOperation:
            v = None
        yield v if v and v.is_finite() and v > 0 else None


def elapsed(row):
    x, y = gaps(row, 1, 3)
    return (0, x, x+y) if x and y else None


def unique(scores, k):
    best = min(v[k] for v in scores.values())
    winners = [j for j, v in scores.items() if v[k] == best]
    return winners[0] if len(winners) == 1 else None


def continuation(x, y):
    same = len(x) == len(y)
    ok = [a is not None and b is not None and abs(a-b) <= LIMIT for a, b in zip(x, y)]
    return ok[0], all(ok), same, same and all(ok)


def trials(path, days):
    t = runpy.run_path(str(HERE/'trace.py'))
    pool = defaultdict(dict)
    for a, b, i, j, x, y in t['links'](path):
        pool[a, b][i] = x[:3]
        pool[b, a][j] = y[:3]
    assert sum(map(len, pool.values())) == 642
    rows = dict(enumerate(t['read'](path, t['PINS'][0]), 2))
    starts = {i: elapsed(rows[i]) for group in pool.values() for i in group}

    def suffix(i):
        return list(gaps(rows[i], 3, int(rows[i]['nClicks'])))

    for (a, b), group in pool.items():
        days.add(a[:-1])
        for i, x in group.items():
            scores = {}
            for j, y in pool[b, a].items():
                if not starts[i] or not starts[j]:
                    continue
                delta = [v-w for v, w in zip(starts[i], starts[j])]
                spread = max(delta)-min(delta)
                if spread <= LIMIT:
                    scores[j] = spread, sum(abs(v-w) for v, w in zip(x, y))
            if len(scores) >= 2:
                timing, pulse = (unique(scores, k) for k in (0, 1))
                query = suffix(i)
                yield a[:-1], timing, pulse, {j: continuation(query, suffix(j)) for j in scores}


def summarize(data, panel):
    for rule in ('timing', 'pulse', 'agree', 'split_timing', 'split_pulse'):
        picks = []
        for day, t, p, tests in data:
            if rule == 'agree' and t != p:
                continue
            if rule.startswith('split') and (not t or not p or t == p):
                continue
            j, k = (p, t) if rule.endswith('pulse') else (t, p)
            if j:
                picks.append((day, tests[j], [v for i, v in tests.items() if i != j],
                              tests[k] if k else None))
        row = dict(panel=panel, rule=rule, ambiguous=len(data), picks=len(picks),
                   days=len({v[0] for v in picks}))
        for h, name in enumerate(TESTS):
            row[name] = sum(v[h] for _, v, _, _ in picks)
            avg = [mean(z[h] for z in others) for _, _, others, _ in picks]
            row[name+'_rival_rate'] = f'{mean(avg):.6f}' if avg else ''
        row['also_full'] = sum(v[-1] and any(z[-1] for z in others)
                               for _, v, others, _ in picks)
        row['only_vs_opposite'] = (sum(v[-1] and not w[-1] for _, v, _, w in picks)
                                   if rule.startswith('split') else '')
        yield row


def main(path):
    days = set()
    data = list(trials(path, days))
    results = list(summarize(data, 'all'))
    for day in sorted(days):
        results.extend(summarize([v for v in data if v[0] == day], day))
        results.extend(summarize([v for v in data if v[0] != day], 'omit_'+day))
    with (HERE/'presuffix.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=results[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(results)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
