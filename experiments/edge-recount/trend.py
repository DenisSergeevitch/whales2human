"""Side-specific credits, slope controls and one omitted outer click.

Usage: python -I trend.py PACIFIC MEDITERRANEAN DOMINICA RETAGGED PAIRS
"""
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from functools import lru_cache
from itertools import permutations
from math import gcd
from pathlib import Path
from statistics import fmean
import hashlib
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit


def features(x):
    """Integer contrasts for exact fits. Constant shifts and scaling cancel."""
    ranks = [sum((v < z)+(v <= z) for v in x) for z in x]
    n = 10 ** -min(0, *(v.as_tuple().exponent for v in x))
    ticks = [int(n*(v-min(x))) for v in x]
    div = gcd(*ticks) or 1
    values = [q//div for q in ticks]
    assert max(values)*len(x)**2 < 2**62
    return values, ranks


@lru_cache(maxsize=6)
def assignments(m):
    """Each entry is a new position for the corresponding old gap."""
    a = np.array(list(permutations(range(m))), dtype=np.int16)
    return a


def conditional(x):
    m = len(x)
    winners = [j for j,v in enumerate(x) if v == max(x)]
    share = 1/len(winners)
    old = ((0 in winners)*share, (m-1 in winners)*share)
    raw = (old[0]-1/m, old[1]-1/m, sum(old)-2/m, old[0]-old[1])
    residuals, mobile = [], []
    grid = assignments(m)
    for weights in features(x):
        scores = grid @ np.asarray(weights, dtype=np.int64)
        positions = grid[scores == scores[0]][:, winners]
        left, right = (positions == 0).sum(axis=1), (positions == m-1).sum(axis=1)
        edges = left+right
        mobile.append(bool(edges.min() != edges.max()))
        residuals.append((old[0]-share*left.mean(), old[1]-share*right.mean(),
                          sum(old)-share*edges.mean()))
    return raw, residuals, mobile


def directional(x, entry):
    # Every potentially winning gap can receive full credit.
    candidates = [i for i,z in enumerate(x) if z >= max(x)-Decimal('.001')]
    m = len(x)
    for weights, base in (((1, 0), Fraction(1, m)), ((0, 1), Fraction(1, m)),
                          ((1, 1), Fraction(2, m)), ((1, -1), Fraction(0))):
        vals = [weights[0]*(i == 0)+weights[1]*(i == m-1)-base for i in candidates]
        yield audit.Range(entry.required, min(vals), max(vals))


def describe(calls):
    by_day, by_side = defaultdict(list), defaultdict(list)
    for r in calls:
        x = r.gaps
        if not 4 <= len(x) <= 9:
            continue
        present = audit.uncertain(x)
        if present:
            by_side[r.day].append(list(directional(x, present)))
        if min(x) > Decimal('.050') and max(x) <= Decimal('1.5')*min(x):
            by_day[r.day].append(x)
    print('side bounds first, last, combined, first minus last')
    for j in range(4):
        blocks = [audit.envelope([r[j] for r in rows]) for rows in by_side.values()]
        total = audit.envelope(blocks)
        print(j+1, audit.display((total.lo, total.hi)))
    return by_day


def show_contrasts(by_day):
    details = {d:[(conditional(x), x.count(max(x)) == 1) for x in rows]
               for d,rows in by_day.items()}
    for untied in (False, True):
        sample = {d:[c for c,u in rows if u or not untied] for d,rows in details.items()}
        sample = {d:rows for d,rows in sample.items() if rows}
        print('unique maximum only', untied, 'rows', sum(map(len, sample.values())),
              'days', len(sample))
        for j, name in enumerate(('uniform','time slope','rank slope')):
            def score(c):
                return c[0] if j == 0 else c[1][j-1]

            per_day = {d:list(map(fmean,zip(*(score(c) for c in rows))))
                       for d,rows in sample.items()}
            print(name, 'first last both', audit.display(map(fmean,zip(*per_day.values()))))
            if j:
                changing = [sum(c[2][j-1] for c in rows) for rows in sample.values()]
                print('movable rows and days', sum(changing), sum(v > 0 for v in changing))
                for width in (10, 4):
                    labels = {d[:width] for d in sample}
                    if len(labels) > 1:
                        drop = [fmean(r[2] for d,r in per_day.items() if not d.startswith(k))
                                for k in labels]
                        print('delete', ('day' if width == 10 else 'year'),
                              audit.display((min(drop), max(drop))))
                    else:
                        print('empty deletion')

def censoring(rows):
    n_dates = len(rows)
    base = audit.mean([audit.mean([audit.wins(x)[2] for x in calls])
                       for calls in rows.values()])
    for limit in (9, 8):
        for side in ('either','first','last'):
            drops = []
            local = defaultdict(Fraction)
            for d,calls in rows.items():
                n = len(calls)
                changes = []
                for x in calls:
                    m = len(x)
                    if m > limit or max(x[1:-1]) == max(x):
                        continue
                    if side == 'first' and x[0] != max(x):
                        continue
                    if side == 'last' and x[-1] != max(x):
                        continue
                    changes.append((1-Fraction(2, m)+Fraction(2, m+1))/(n*n_dates))
                changes.sort(reverse=True)
                drops.extend(changes)
                for k,change in enumerate(changes, 1):
                    local[Fraction(k,n)] += change
            drops.sort(reverse=True)
            print('size at most', limit, 'side', side, 'candidates', len(drops))
            val = base
            for k, delta in enumerate(drops, 1):
                val -= delta
                if val <= 0:
                    print('minimum', k, 'before after', audit.display((val+delta, val)))
                    break
            else:
                print('no crossing', audit.display([val]))
            if limit == 9 and side == 'either':
                val = base
                # Breakpoints above the available count add zero.
                for cap in sorted(local):
                    val -= local[cap]
                    if val <= 0:
                        print('daily cap', cap, audit.display((cap, val+local[cap], val)))
                        break
                else:
                    print('daily cap does not cross')


if __name__ == '__main__':
    paths = dict(zip(audit.DIGESTS, map(Path, sys.argv[1:]), strict=True))
    for k, path in paths.items():
        if hashlib.sha256(path.read_bytes()).hexdigest() != audit.DIGESTS[k]:
            raise SystemExit('wrong digest for ' + k)
    _, tables = audit.real_tables(paths)
    for name, calls in tables.items():
        print('archive', name)
        measured = describe(calls)
        show_contrasts(measured)
        censoring(measured)
