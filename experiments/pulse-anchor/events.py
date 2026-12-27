"""Rebuild matched clicks and their within-series timing and IPI deviations."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal as D, ROUND_HALF_UP
from hashlib import sha256
from dataclasses import dataclass
from pathlib import Path

DATES = {'sw078': '2015-03-19', 'sw090': '2015-03-31', 'sw091': '2015-04-01',
         'sw119': '2014-04-29', 'sw133': '2016-05-12'}
FOCUS = ((2184, 2471), (2185, 2472), (2187, 2474))


def table(path, digest):
    assert sha256(path.read_bytes()).hexdigest() == digest
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def marks(r):
    t = D(r['TsTo'])
    for k in range(1, int(r['nClicks']) + 1):
        if k > 1:
            d = D(r.get(f'ICI{k-1}') or 0)
            if not d.is_finite() or d <= 0:
                break
            t += d
        x = D(r.get(f'IPI{k}') or 0)
        yield t*1000, x


def load(directory):
    root = Path(directory)
    t = table(root/'S19A/dswp-2014-2016-retagged-maor-2025.csv',
              '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    p = table(root/'pairs.csv',
              '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
    rows = {i: r for i, r in enumerate(t, 2) if r['Tag'][:5] in DATES}
    ticks = {i: list(marks(r)) for i, r in rows.items()}
    links = [(int(r['line']), int(r['other_line'])) for r in p if r['table'] == 'S19A']
    streams = defaultdict(list)
    for i, g in ticks.items():
        streams[rows[i]['Tag']].extend((t, i, j) for j, (t, _) in enumerate(g))
    bad = set()
    for stream in streams.values():
        stream.sort()
        for k, (t, i, j) in enumerate(stream):
            q = k+1
            while q < len(stream) and stream[q][0]-t <= 1:
                _, h, m = stream[q]
                if i != h:
                    bad.update([(i, j), (h, m)])
                q += 1
    return rows, ticks, links, bad


@dataclass
class Case:
    date: str
    ids: tuple
    span: D
    values: dict
    d: tuple
    p: list


def extract(raw, limit=10, low=False, global_unique=False):
    rows, times, links, bad = raw
    def key(i, j):
        return (i, '') if global_unique else (i, rows[j]['Tag'])
    degree = Counter(key(i, j) for a, b in links for i, j in [(a, b), (b, a)])
    stats = defaultdict(Counter)
    cases = []
    detail = {}
    for a, b in links:
        day = DATES[rows[a]['Tag'][:5]]
        assert day == DATES[rows[b]['Tag'][:5]]
        stat = stats[day]
        stat['links'] += 1
        if degree[key(a, b)] != 1 or degree[key(b, a)] != 1:
            stat['multi'] += 1
            continue
        n = int(rows[a]['nClicks'])
        x, y = times[a], times[b]
        if n < 3 or n != int(rows[b]['nClicks']) or len(x) != n or len(y) != n:
            stat['length'] += 1
            continue
        lag = [v[0]-u[0] for u, v in zip(x, y)]
        span = max(lag)-min(lag)
        clock = [(u[0]+v[0])/2 for u, v in zip(x, y)]
        valid = {}
        for j in range(n):
            if (a, j) in bad or (b, j) in bad:
                continue
            z = (x[j][1], y[j][1])
            if all(t.is_finite() and 1 <= t <= 10 and (not low or t > D('2.72')) for t in z):
                valid[j] = tuple(int((t*120).to_integral_value(rounding=ROUND_HALF_UP)) for t in z)
        middle = [j for j in valid if j-1 in valid and j+1 in valid]
        if (a, b) in FOCUS:
            detail[a, b] = n, span, valid, middle
        if span > limit:
            stat['span'] += 1
            continue
        if not middle:
            stat['missing'] += 1
            continue
        stat.update({'used': 1, 'all_marks': n, 'valid': len(valid), 'centers': len(middle)})
        weights = {j: (clock[j]-clock[j-1])/(clock[j+1]-clock[j-1]) for j in middle}

        def residual(z, div):
            return tuple(float((z[j]-z[j-1]-weights[j]*(z[j+1]-z[j-1]))/div)
                         for j in middle)

        delta = [D(v-u) for u, v in valid.values()]
        rotations = [residual(dict(zip(valid, delta[k:]+delta[:k])), 120)
                     for k in range(len(valid))]
        cases.append(Case(day, (a, b), span, valid, residual(lag, 1), rotations))
    return cases, stats, detail


def flags(u, v):
    lo, hi = sorted((u, v))
    return (hi-lo <= 12, abs(hi-2*lo) <= 24, 19*lo <= 10*hi <= 21*lo, abs(hi-3*lo) <= 36)


def summary(cases, stats, detail):
    print('date links multi length span no_triplet used all_marks valid centers'
          ' same half ratio third')
    for day, counts in sorted(stats.items()):
        tags = [flags(u, v) for case in cases if case.date == day for u, v in case.values.values()]
        print(day, *(counts[k] for k in ('links', 'multi', 'length', 'span', 'missing',
                                         'used', 'all_marks', 'valid', 'centers')),
              *(sum(t) for t in zip(*tags)))
    if detail is None:
        return
    for key in FOCUS:
        n, span, valid, middle = detail[key]
        print('focus', key, 'n, lag range ms, centers', n, span, [j+1 for j in middle])
        print('ordinal, left/right ms, ratio, half residual ms, same half ratio third')
        for i in range(n):
            if i not in valid:
                print(i+1, 'unavailable')
                continue
            u, v = valid[i]
            lo, hi = sorted((u, v))
            print(i+1, f'{u/120:.6f} {v/120:.6f} {hi/lo:.5f} {(hi/2-lo)/120:.6f}',
                  *map(int, flags(u, v)))
