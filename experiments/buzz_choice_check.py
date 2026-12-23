"""Recount --cases from stdin with direct odds. Compare lags on common coverage."""
import json
import math
import sys
from itertools import combinations
from statistics import mean


def choose(rows, outcome, model, label):
    base, updated, wins, turns = [], [], [], set()
    for x, y in combinations(rows, 2):
        if x[1] != y[1] or x[3] != y[3] or x[outcome] == y[outcome]:
            continue
        if y[outcome] == '1':
            x, y = y, x
        a, b = math.exp(float(x[model])), math.exp(float(y[model]))
        base.append(-math.log(a/(a+b)))
        a *= 1.5 if x[label] == '1' else 1
        b *= 1.5 if y[label] == '1' else 1
        updated.append(-math.log(a/(a+b)))
        if x[label] != y[label]:
            wins.append(int(x[label]))
            if x[label] == '1':
                turns.add((x[1], x[2]))
    losses = [mean(base), mean(updated)] if base else [None, None]
    return [len(base), *losses], [sum(wins), len(wins), len(turns)]


def check(lines):
    cases = [x.split()[1:] for x in lines if x.startswith('case ')]
    grid = [json.loads(x[5:]) for x in lines if x.startswith('pass ')]
    assert [x['n'] for x in grid] == list(range(1, 31))
    for run in grid:
        index = run['n']-1
        label, model = 12+index//5 % 3, 7+index % 5
        gains = []
        for s in run['dates']:
            rows = [x for x in cases if x[0] == s['day'] and x[label] != '-']
            assert len(rows) == s['eligible']
            losses, counts = choose(rows, 5+index//15, model, label)
            assert counts == [s['wins'], s['other'][0], s['informative']]
            assert losses[0] == s['all'][0]
            if losses[0]:
                assert max(abs(a-b) for a, b in zip(losses, s['all'])) < 1e-12
                gains.append(losses[1]-losses[2])
        assert abs(mean(gains)-run['gain']) < 1e-12
    print('checked', len(grid), 'passes on', len(cases), 'alarms')

    for day in ('Gulf', 'April', 'May'):
        rows = [x for x in cases if x[0] == day and '-' not in x[12:14]]
        print('switch', day, [(x[1], x[2], x[12], x[13]) for x in rows
                              if x[5] == '1' and x[12] != x[13]])
        for label in (12, 13):
            gains = []
            for m in range(7, 12):
                (n, base, updated), counts = choose(rows, 5, m, label)
                if n:
                    gains.append(round(base-updated, 6))
            print('common', day, label-11, len(rows), n, counts, gains)


if __name__ == '__main__':
    check(sys.stdin.readlines())
