"""Minimize lag error under alternative source positions in a local two-tag model."""
from statistics import median
import numpy as np
from scipy.optimize import linprog
import argparse
import csv
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate, combinations
from pathlib import Path
from typing import NamedTuple

PIN = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
MS = 1_000_000  # nanoseconds
SEC = 1000 * MS


def ticks(x):
    return round(Decimal(x or '0') * SEC)


class Row(NamedTuple):
    line: int
    day: str
    tag: str
    start: int
    gaps: tuple
    rec: str
    credit: str

    @property
    def marks(self):
        return tuple(accumulate(self.gaps, initial=self.start))


def load():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv', type=Path)
    parser.add_argument('--details', action='store_true')
    args = parser.parse_args()
    if sha256(args.csv.read_bytes()).hexdigest() != PIN:
        raise ValueError('Expected pinned S19A')
    tags = defaultdict(list)
    with args.csv.open(encoding='utf-8', newline='') as src:
        for line, r in enumerate(csv.DictReader(src), 2):
            n, tag = int(r['nClicks']), r['Tag']
            day = r['Date'][-4:] + '-' + tag[2:5]
            g = tuple(ticks(r[f'ICI{i}']) for i in range(1, min(n, 41)))
            if not g or min(g) <= 0 or len(g) != n-1:
                g = ()
            tags[tag].append(Row(line, day, tag, ticks(r['TsTo']), g,
                                 r['REC'], r['Focal']))
    for tag in tags:
        tags[tag].sort(key=lambda x: (x.start, x.line))
    rows = [x for series in tags.values() for x in series]
    pairs = [(tags[a], tags[b]) for a, b in combinations(sorted(tags), 2)
             if tags[a][0].day == tags[b][0].day]
    print('rows complete >=4 tags dates tag-pairs', len(rows), sum(bool(x.gaps) for x in rows),
          sum(len(x.gaps) >= 3 for x in rows), len(tags), len({x.day for x in rows}), len(pairs))
    return pairs, args.details


def candidates(left, right, ms=2):
    return [(a, b) for a in left if len(a.gaps) >= 3 for b in right
            if len(a.gaps) == len(b.gaps)
            and all(abs(x-y) <= ms*MS for x, y in zip(a.gaps, b.gaps))]


def unique(edges):
    l, r = Counter(x for x, y in edges), Counter(y for x, y in edges)
    return [(x, y) for x, y in edges if l[x] == r[y] == 1]


def credit(z):
    return {('1.0','0.0'): 'A', ('0.0','1.0'): 'B', ('0.0','0.0'): 'N',
            ('1.0','1.0'): 'X'}.get(tuple(r.credit for r in z), '?')


def lag(z, middle=False):
    a,b = z
    if middle:
        return median(y-x for x,y in zip(a.marks,b.marks))/MS
    return (b.start-a.start)/MS


def nearby(x, y):
    return x != y and all(abs(a.start-b.start) <= 60*SEC for a,b in zip(x,y))


def cases(pairs):
    counts = Counter()
    for left, right in pairs:
        links = unique(candidates(left, right))
        kept = [x for x in links if any(nearby(x,y) and abs(lag(x)-lag(y)) <= 100
                                        for y in links)]
        counts['links'] += len(links)
        for target in kept:
            label = credit(target)
            counts[label] += 1
            if label not in ('A','B','N'):
                continue
            refs = [x for x in kept if nearby(x,target) and credit(x) in ('A','B')]
            if len(set(map(credit, refs))) == 2:
                counts['both '+label] += 1
                yield target, refs
    print('selection', dict(counts))


def error(refs, target, mode, rate=4, middle=False, sign=1):
    # Variables C_i and D_i at each reference or target time, then common slack.
    # Center the lag to avoid fitting a large absolute clock offset.
    group = sorted([*refs, target], key=lambda z: z[0].start)
    k = len(group)
    eye = np.eye(2*k+1)
    # Post hoc opportunity check, independent of the target lag.
    minimum = mode == 'min-D'
    center = lag(refs[0] if minimum else target, middle)
    constraints = []
    for i,z in enumerate(group):
        c,d,e = eye[i], eye[i+k], eye[-1]
        if i:
            dt = (z[0].start-group[i-1][0].start)/SEC
            for v, limit in ((c-eye[i-1], 0.05), (d-eye[i+k-1], rate)):
                constraints.extend([(v, dt*limit), (-v, dt*limit)])
        if minimum and z == target:
            continue
        obs = lag(z, middle)-center
        model = mode if z == target else credit(z)
        if model == 'base':
            continue
        if model == 'free':
            # Observed interval must intersect [C-D, C+D].
            constraints.extend([(c-d-e, obs), (-c-d-e, -obs)])
        else:
            pred = c + (1 if model == 'A' else -1)*sign*d
            constraints.extend([(pred-e, obs), (-pred-e, -obs)])
    a,b = zip(*constraints)
    objective = eye[k+group.index(target)] if minimum else eye[-1]
    bounds = [(None, None)]*k + [(0, None)]*k + [(1, 1) if minimum else (0, None)]
    fit = linprog(objective, A_ub=a, b_ub=b, bounds=bounds, method='highs')
    if not fit.success:
        raise ValueError(fit.message)
    return fit.fun


def score(data, marked, rate=4, middle=False, primary=False, details=False):
    by_date, coverage, counts = defaultdict(Counter), defaultdict(Counter), Counter()
    widths = []
    for q, refs in data:
        label, day = credit(q), q[0].day
        a,b = q
        status = ('B absent' if (b.tag,b.rec) not in marked else
                  'A absent' if (a.tag,a.rec) not in marked else 'both marked')
        if not middle:
            least = error(refs, q, 'min-D', rate)
            group = 'target' if label == 'N' else 'masked'
            counts[group+' min D zero'] += least <= 1e-7
            counts[group+' min D above 1 ms'] += least > 1+1e-7
            if details:
                print('minimum D at 1 ms', a.line, b.line, least)
        errs = [error(refs,q,m,rate,middle) for m in ('base','free','A','B')]
        base, free, x, y = errs
        assert base <= free+1e-6 and free <= min(x,y)+1e-6
        if label != 'N':
            counts['masked'] += 1
            counts['masked opposite fits'] += (y if label == 'A' else x) <= 1+1e-7
            counts['masked true fails'] += (x if label == 'A' else y) > 1+1e-7
            counts['masked both fail'] += min(x,y) > 1+1e-7 and free <= 1+1e-7
        else:
            widths.append(min(x,y)-free)
            if primary and free > 1+1e-7:
                for r in refs:
                    dt = abs(r[0].start-a.start)/SEC
                    # A is the upper edge of the band, B the lower.
                    gap = (lag(q)-lag(r))*(1 if credit(r)=='A' else -1)
                    bound = max(0, (gap-(0.05+rate)*dt)/2)
                    print('pair bound', a.line, r[0].line, round(gap,6), dt, round(bound,6))
            for tol in (0.25,1,2):
                limit = tol+1e-7
                verdict = ('references fail' if base > limit else 'free fails' if free > limit
                           else 'exclude' if min(x,y) > limit else 'both' if max(x,y) <= limit
                           else 'A only' if x <= limit else 'B only')
                counts[str(tol)+' '+verdict] += 1
                if tol == 1:
                    by_date[day][verdict] += 1
                    coverage[status][verdict] += 1
                    if primary and verdict == 'exclude':
                        robust = True
                        for r in refs:
                            subset = [z for z in refs if z != r]
                            # Removing an observation cannot break a feasible free fit.
                            robust &= min(error(subset,q,m) for m in ('A','B')) > limit
                        counts['robust'] += robust
            if primary:
                rev = [error(refs,q,m,sign=-1) for m in ('free','A','B')]
                counts['reversed free fits'] += rev[0] <= 1+1e-7
                counts['reversed excludes'] += rev[0] <= 1+1e-7 < min(rev[1:])
                errs.extend(rev)
        if details:
            print('case', a.line, b.line, label, status, [round(v,6) for v in errs],
                  [(r.line,s.line) for r,s in refs])
    print('rate', rate, 'median', middle, dict(counts), 'max width ms', round(max(widths),9))
    if primary:
        for key, c in sorted({**by_date, **coverage}.items()):
            print(key, dict(c))


def main():
    pairs, details = load()
    marked = {(r.tag,r.rec) for x,y in pairs for stream in (x,y)
              for r in stream if r.credit == '1.0'}
    data = list(cases(pairs))
    score(data, marked, primary=True, details=details)
    score(data, marked, rate=1)
    score(data, marked, rate=8)
    score(data, marked, middle=True)


if __name__ == '__main__':
    main()
