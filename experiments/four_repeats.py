"""Exact expected streak frequencies, conditional on two observed orders."""
import sys
from itertools import permutations
from pathlib import Path

from opening_history import cohort, fit, mean

ORDERS = tuple(permutations(range(4)))
MODELS = ('recorded', 'marginal', 'one', 'two', 'repeat', 'local')


def measures(a, b, c, d):
    return ((int(b == c) + int(c == d))/2, int(b == c == d), int(a == b == c == d))


def forecast(predict, run):
    a, b, c, d = run[:4]
    totals = [[0.] * 4 for _ in MODELS[1:]]
    for third in ORDERS:
        first = predict((a, b), third)
        for fourth in ORDERS:
            second = predict((a, b, third), fourth)
            values = (*measures(a, b, third, fourth), 1.)
            for row, p, q in zip(totals, first, second):
                for i, v in enumerate(values):
                    row[i] += p*q*v
    assert all(abs(row[-1]-1) < 1e-12 for row in totals)
    return [measures(a, b, c, d)] + [row[:3] for row in totals]


def main(runs):
    dates = sorted({key[0] for key, r in runs if len(r) >= 4})
    counts = total = 0
    daily = []
    print('Date, starts, four identical for', *MODELS)
    for day in dates:
        predict = fit([(k, r) for k, r in runs if k[0] != day])
        rows = [forecast(predict, r) for k, r in runs if k[0] == day and len(r) >= 4]
        counts += sum(x[0][2] for x in rows)
        total += len(rows)
        daily.append([mean(m) for m in zip(*rows)])
        print(day, len(rows), *(m[2] for m in daily[-1]))
    print('Raw', counts, total)
    print('Model, mean repeat, both steps repeat, four identical, deletion min/max for four')
    for name, series in zip(MODELS, zip(*daily)):
        omissions = [mean(series[:i]+series[i+1:])[2] for i in range(len(series))]
        print(name, *mean(series), min(omissions), max(omissions))


if __name__ == '__main__':
    main(cohort(*map(Path, sys.argv[1:])))
