"""Independent check of the selection experiment in plan.md.

Usage: python -I check.py PACIFIC MEDITERRANEAN DOMINICA PAIRS
Work in rational nanoseconds.
No rows, identifiers or masks are written.
"""
import csv
import hashlib
import itertools
from collections import defaultdict
from datetime import datetime
from fractions import Fraction
from pathlib import Path
import statistics
import sys
from importlib.util import module_from_spec,spec_from_file_location


spec = spec_from_file_location('screens',Path(__file__).with_name('screens.py'))
quality = module_from_spec(spec)
spec.loader.exec_module(quality)


def load(path, checksum):
    if hashlib.sha256(path.read_bytes()).hexdigest() != checksum:
        raise ValueError('input digest mismatch')
    with path.open(encoding='utf-8-sig', newline='') as f:
        yield from csv.DictReader(f)


def read_views(p, m, d, pairs):
    seconds = set()
    for r in load(pairs, '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b'):
        if r['table'] == 'DominicaCodas':
            i, j = sorted((int(r['line']), int(r['other_line'])))
            seconds.add(int(r['click_twice']) if r['click_twice'] else j)
    src = (
        ('S02', p, '96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf'),
        ('S782M', m, '67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71'),
        ('S01', d, '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'),
    )
    for name, path, digest in src:
        calendar = defaultdict(list)
        for i, row in enumerate(load(path, digest), 2):
            r = {k.lower(): v.strip() for k,v in row.items()}
            n = int(float(r['nclicks']))
            if not 5 <= n <= 10:
                continue
            fields = [r[f'ici{k}'] for k in range(1, n)]
            if any(x in {'', 'NA', '#N/A'} for x in fields):
                continue
            x = [Fraction(v)*1000000000 for v in fields]
            if min(x) < 15000000:
                continue
            if name == 'S02':
                if len(r['date'])!=10 or r['date'][:4]!=r['year']:
                    continue
                day = r['date']
                residual = [v % 5000000 for v in x]
                if quality.first_month <= day[:7] <= quality.last_month and all(
                        v < 51000 or v > 4949000 for v in residual):
                    continue
            elif name == 'S782M':
                if int(r['codanum']) in quality.repeats or r['codacontam'].casefold() != 'clean':
                    continue
                day = datetime.strptime(r['date'], '%m/%d/%Y').date().isoformat()
            else:
                day = datetime.strptime(r['date'].replace('-', '/'), '%d/%m/%Y').date().isoformat()
                if day == quality.excluded or i in seconds:
                    continue
            calendar[day].append(x)
        yield name, calendar


def avg(bounds, side):
    """Solve the fractional optimisation by asking whether a given mean is possible."""
    mandatory = [row[side] for row in bounds if row[0]]
    optional = [row[side] for row in bounds if not row[0]]
    if not mandatory:
        return min(optional) if side == 1 else max(optional)
    # For q below the minimum, even the smallest sum of (score - q)
    # is positive. For the maximum use the largest sum instead.
    a,b = -1., 1.
    for _ in range(52):
        q = (a+b)/2
        test = sum(mandatory)-len(mandatory)*q
        test += sum((min if side == 1 else max)(0., z-q) for z in optional)
        if test > 0:
            a = q
        else:
            b = q
    return (a+b)/2


def brute():
    tests = 0
    pieces = ((False, -.5, .5), (True, -.25, -.25),
              (False, .125, .125), (False, -.5, -.5), (True, -.5, .5))
    for k in range(1, 5):
        for table in itertools.product(pieces, repeat=k):
            values = [statistics.mean(x for x in draw if x is not None)
                      for draw in itertools.product(*[r[1:] if r[0] else (None, *r[1:])
                                                       for r in table])
                      if any(x is not None for x in draw)]
            assert abs(avg(table, 1)-min(values)) < 1e-12
            assert abs(avg(table, 2)-max(values)) < 1e-12
            tests += 1
    print('exhaustive envelope cases', tests)

def confirm(name, table):
    nominal, intervals = {}, []
    size = 0
    for d, codas in table.items():
        scores = []
        rows = []
        for x in codas:
            m = len(x)
            base = 2./m
            if min(x) > 50000000 and 2*max(x) <= 3*min(x):
                # Award each tied winner the edge credit it could receive.
                marks = [int(j == 0 or j+1 == m) for j in range(m) if x[j] == max(x)]
                scores.append([val-base for val in (marks[0], statistics.mean(marks),
                                                    min(marks), max(marks))])
            up = [v+500000 for v in x]
            down = [v-500000 for v in x]
            if min(up) <= 50000000 or max(down)*2 > min(up)*3:
                continue
            fixed = min(down) > 50000000 and max(up)*2 <= min(down)*3
            # A position is possible only when its upper endpoint reaches
            # every competing lower endpoint.
            at_edge = [int(j in (0,m-1)) for j in range(m) if up[j] >= max(down)]
            rows.append((fixed, min(at_edge)-base, max(at_edge)-base))
        if scores:
            size += len(scores)
            nominal[d] = list(map(statistics.mean, zip(*scores)))
        if rows:
            intervals.append((any(r[0] for r in rows), avg(rows, 1), avg(rows, 2)))

    result = list(map(statistics.mean, zip(*nominal.values())))
    adverse = sum(r[2] for r in nominal.values())
    deleted = []
    for width in (10, 4):
        worst = []
        for g in {d[:width] for d in nominal}:
            lost = [r[2] for d,r in nominal.items() if d[:width] == g]
            worst.append((adverse-sum(lost))/(len(nominal)-len(lost)))
        deleted.append(min(worst))
    print(name, size, len(nominal), 'first, fractional, lower, upper, worst drop-day, '
          'drop-year, lower and upper with measurement error')
    print(*(f'{x:+.8f}' for x in [*result, *deleted, avg(intervals, 1), avg(intervals, 2)]))


if __name__ == '__main__':
    brute()
    for source, samples in read_views(*map(Path, sys.argv[1:])):
        confirm(source, samples)
