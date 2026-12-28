"""Length-specific contrasts and every ratio cutoff from 1.3 to 1.5.

Usage: python -I scope.py PACIFIC MEDITERRANEAN DOMINICA PAIRS
"""
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from itertools import groupby
from pathlib import Path
from statistics import fmean
import hashlib
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trend


def sweep(sample):
    """Update date means exactly after whole groups of equal ratios."""
    def threshold(item):
        _, x = item
        return max(Fraction(13,10), Fraction(max(x))/Fraction(min(x)))
    ordered = sorted(sample, key=threshold)
    sums, counts = defaultdict(lambda: [0]*4), defaultdict(int)
    totals, results = [Fraction()]*4, []
    seen = 0
    for _, block in groupby(ordered, key=threshold):
        for d,x in block:
            m = len(x)
            seen += 1
            winners = [k for k in range(m) if x[k] == max(x)]
            signs = [(v == 0)-(v == m-1) for v in winners]
            values = [min(signs), max(signs), min(map(abs, signs))-Fraction(2,m),
                      max(map(abs, signs))-Fraction(2,m)]
            n = counts[d]
            for j, score in enumerate(values):
                if n:
                    totals[j] -= Fraction(sums[d][j], n)
                sums[d][j] += score
                totals[j] += Fraction(sums[d][j], n+1)
            counts[d] += 1
        results.append((seen, len(counts), *(v/len(counts) for v in totals)))
    assert threshold(ordered[0]) == Fraction(13,10)
    ranges = list(zip(*results))
    limits = [op(col) for col,op in zip(ranges[2:],(min,max,min,max))]
    print('cutoffs', len(results), 'rows', min(ranges[0]), max(ranges[0]),
          'days', min(ranges[1]), max(ranges[1]), 'first-last and edge excess',
          trend.audit.display(limits))


def run(records):
    selected, by_size = [], defaultdict(lambda: defaultdict(list))
    for r in records:
        x = r.gaps
        if not (4 <= len(x) <= 9 and min(x) > Decimal('.050') and
                2*max(x) <= 3*min(x)):
            continue
        selected.append((r.day,x))
        score, adjusted, _ = trend.conditional(x)
        by_size[len(x)][r.day].append((score[3],score[2],adjusted[0][2],adjusted[1][2]))
    for m, dates in sorted(by_size.items()):
        vectors = [tuple(map(fmean,zip(*values))) for values in dates.values()]
        print('gaps', m, 'days', len(dates), 'rows', sum(map(len, dates.values())),
              'first-last, excess over uniform, time, rank',
              trend.audit.display(map(fmean,zip(*vectors))))
    sweep(selected)
    sweep([(d,x) for d,x in selected if len(x)==4])


if __name__ == '__main__':
    paths = dict(zip(trend.audit.DIGESTS, map(Path, sys.argv[1:]), strict=True))
    for k,path in paths.items():
        if hashlib.sha256(path.read_bytes()).hexdigest() != trend.audit.DIGESTS[k]:
            raise SystemExit('wrong digest for ' + k)
    _, tables = trend.audit.real_tables(paths)
    for name,calls in tables.items():
        print('archive', name)
        run(calls)
