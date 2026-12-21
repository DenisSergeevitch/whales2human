"""Recompute all 52 model-selection comparisons from observed prefixes."""
import sys
from collections import defaultdict
from math import log2
from pathlib import Path

from opening_history import cohort, fit, mean


def evaluate(runs, label):
    scores = defaultdict(list)
    for day in sorted({key[0] for key, run in runs}):
        predict = fit([(key, run) for key, run in runs if key[0] != day])
        for key, run in runs:
            if key[0] != day:
                continue
            for i in range(2, len(run)):
                q0, q1, q2, rep, local = predict(run[:i], run[i])
                scores[key].append(tuple(log2(q2 / p) for p in (q1, q0, rep, local)))
    callers, days = defaultdict(list), defaultdict(list)
    for key, values in scores.items():
        callers[key[:2]].append(mean(values))
    for (day, caller), values in callers.items():
        days[day].append(mean(values))
    if label in ('primary', 'disjoint'):
        for day, values in days.items():
            print('date', label, day, *mean(values))
        print('pooled', label, *mean(row for block in scores.values() for row in block))
    gains = mean(mean(values) for values in days.values())
    print('check', label, sum(map(len, scores.values())), *gains)
    return gains


def main(runs):
    print('Gains over one order, marginal, repetition and local counts')
    checks = [evaluate(runs, 'primary')]
    for omitted in sorted({key[0] for key, run in runs}):
        checks.append(evaluate([(k, r) for k, r in runs if k[0] != omitted], omitted))
    # Drop leftover calls and never link across two three-call blocks.
    blocks = [(k, r[i:i+3]) for k, r in runs for i in range(0, len(r)-2, 3)]
    checks.append(evaluate(blocks, 'disjoint'))
    assert len(blocks) == 338 and len(checks) == 13
    passed = sum(gain > 0 for row in checks for gain in row)
    print('Passed', passed, 'of 52. Keep', 'q2' if passed == 52 else 'q1')


if __name__ == '__main__':
    main(cohort(*map(Path, sys.argv[1:])))
