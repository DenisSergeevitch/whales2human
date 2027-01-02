"""T-3810. Exact expectation and variance for nested samples of coda ranks."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
from decimal import Decimal
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import combinations, product
from math import comb, sqrt
from pathlib import Path
from statistics import median

DIGEST = '67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71'
# T-3340's later copy, specified by codanum, not CSV line.
SECOND = {*range(135, 149), 278, 279, 1029, 1030, *range(1032, 1039),
          2976, 3090, 3091, 3092, 3095, 3096, 5917, 6101}


def read(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Expected the original S782M analysed codas CSV")
    rows = []
    with path.open(encoding='utf-8-sig', newline='') as handle:
        for r in csv.DictReader(handle):
            day = date(*(int(r[k]) for k in ('year', 'month', 'day')))
            area, group, file, label = (r[k] for k in ('loc', 'grpvar', 'file', 'codatype'))
            n = int(r['nclicks'])
            if not (area and group and file and label and 3 <= n <= 10):
                continue
            gaps = tuple(Decimal(r[f'ICI{i}']) for i in range(1, n))
            if not all(g.is_finite() and g > 0 for g in gaps):
                continue
            q = Decimal(r['codamax'])
            clean = r['codacontam'].strip().lower() == 'clean'
            rows.append(((day, area, group), file, (label, n), gaps,
                         int(r['codanum']), clean, q.is_finite() and q >= Decimal('.8')))
    print('valid before exclusions', len(rows))
    return rows


def select(rows, later):
    count = Counter((visit[:2], gaps) for visit, _, _, gaps, *_ in rows)
    cells = defaultdict(list)
    for visit, file, label, gaps, num, clean, confident in rows:
        if (num in SECOND if later else count[visit[:2], gaps] > 1):
            continue
        cells[visit, file, label].append((sum(gaps), clean, confident))
    return cells


def medians(cells, clean=False, confident=False):
    return {key: spans for key, entries in cells.items()
            if (spans := [span for span, ok, high in entries
                          if (ok or not clean) and (high or not confident)])}


def graph(cells, guard=False, area=None):
    visits = defaultdict(lambda: defaultdict(set))
    for visit, file, label in cells:
        if area is None or visit[1] == area:
            visits[visit][file].add(label)
    for visit, files in sorted(visits.items()):
        for a, b in combinations(sorted(files), 2):
            for u, v in combinations(sorted(files[a] & files[b]), 2):
                if not guard or u[1] != v[1]:
                    yield visit, a, b, u, v


def signs(pair):
    visit, a, b, u, v = pair
    return tuple(((visit, a, t), (visit, b, t)) for t in (u, v))


def weights(keys, pooled=False):
    n = Counter(p[:3] for p in keys)
    m = Counter(visit[0] for visit, _, _ in n)
    return {p: F(1, len(keys) if pooled else n[p[:3]] * m[p[0][0]] * len(m))
            for p in keys}


def mean(values, keys=None, pooled=False):
    return sum(w * values[k] for k, w in weights(values if keys is None else keys, pooled).items())


def points(cells, keys):
    mids = {k: median(v) for k, v in cells.items()}
    result = {}
    for p in keys:
        a, b = (sgn(mids[i], mids[j]) for i, j in signs(p))
        result[p] = F(1 + a*b, 2)
    return result


def sgn(x, y):
    return int(x > y) - int(x < y)


def distribution(spans, keep):
    """Map a median to the number of retained subsets yielding it."""
    a = sorted(map(F, spans))
    n = len(a)
    if not 1 <= keep <= n:
        raise ValueError('require 1 <= retained <= available')
    counts = Counter()
    h = keep // 2
    if keep % 2:
        for i in range(h, n-h):
            counts[a[i]] += comb(i, h)*comb(n-i-1, h)
    else:
        for i, j in combinations(range(h-1, n-h+1), 2):
            counts[(a[i]+a[j])/2] += comb(i, h-1)*comb(n-j-1, h-1)
    assert counts.total() == comb(n, keep)
    return counts


class Thinning:
    """One random median per cell. Each comparison is (1+S1*S2)/2."""
    def __init__(self, cells, retained):
        self.mass = {k: distribution(cells[k], len(v)) for k, v in retained.items()}

    @cache
    def given(self, edge, fixed, x):
        """Expected sign with the shared cell fixed at median x."""
        other = self.mass[edge[1] if edge[0] == fixed else edge[0]]
        diff = sum(count * sgn(x, y) for y, count in other.items())
        return F(diff if edge[0] == fixed else -diff, other.total())

    @cache
    def first(self, edge):
        left = self.mass[edge[0]]
        return sum(w*self.given(edge, edge[0], x) for x, w in left.items()) / left.total()

    @cache
    def joint(self, e, f):
        """Two signs of one label. Files are always in sorted order."""
        shared = set(e) & set(f)
        if not shared:
            return self.first(e)*self.first(f)
        if len(shared) == 2:
            assert e == f
            a, b = (self.mass[x] for x in e)
            ties = sum(w*b[x] for x, w in a.items())
            return 1 - F(ties, a.total()*b.total())
        k, = shared
        a = self.mass[k]
        return sum(w*self.given(e, k, x)*self.given(f, k, x)
                   for x, w in a.items()) / a.total()

    def moments(self, keys):
        """Compute exact per-comparison means and nonzero covariance terms."""
        mu, cov = {}, {}
        seen = defaultdict(set)
        for p in keys:
            a, b = signs(p)
            mu[p] = (1 + self.first(a)*self.first(b))/2
            neighbours = {p}
            for c in a+b:
                neighbours.update(seen[c])
                seen[c].add(p)
            for q in neighbours:
                by_label = defaultdict(list)
                for e in (a, b) + signs(q):
                    by_label[e[0][-1]].append(e)
                value = F(1)
                for edges in by_label.values():
                    value *= self.first(*edges) if len(edges) == 1 else self.joint(*edges)
                term = (value - (2*mu[p]-1)*(2*mu[q]-1))/4
                if term:
                    cov[p, q] = term
        self.first.cache_clear()
        self.given.cache_clear()
        self.joint.cache_clear()
        return mu, cov


def variance(cov, w):
    return sum((1 if i == j else 2)*w[i]*w[j]*v for (i, j), v in cov.items())


def simple_check():
    # Both odd and even retained counts, ties and shared endpoints/inverted signs.
    visit = ('day', 'area', 'group')
    source = {(visit, file, (label, 4)): list(map(Decimal, values))
              for (file, label), values in zip(product('ABC', 'uvw'),
              ['144', '47', '257', '25', '32', '27', '244', '46', '124'])}
    keep = {k: v[:2] for k, v in source.items()}
    keep[visit, 'A', ('v', 4)] = [Decimal(4)]
    panel = list(graph(source))
    mu, cov = Thinning(source, keep).moments(panel)
    variants = [list(combinations(v, len(keep[k]))) for k, v in source.items()]
    totals = [mean(points(dict(zip(source, draw)), panel)) for draw in product(*variants)]
    m = sum(totals)/len(totals)
    v = sum((x-m)**2 for x in totals)/len(totals)
    assert m == mean(mu) and v == variance(cov, weights(panel))
    print('exhaustive subsets', len(totals), 'mean', m, 'variance', v)


def report(cut, title, guard=False, area=None):
    p = points(cut, graph(cut, guard, area))
    n = sum(len(v) for k, v in cut.items() if area is None or k[0][1] == area)
    days, pairs = len({k[0][0] for k in p}), len({k[:3] for k in p})
    print(title, 'calls/days/pairs/tests', n, days, pairs, len(p),
          'agree/oppose/tie', *[list(p.values()).count(x) for x in (1, 0, F(1, 2))],
          'date/pooled', f'{float(mean(p)):.8f}', f'{float(mean(p, pooled=True)):.8f}')
    return p


def analyse(cells, guard=False, area=None, verbose=False):
    raw, cut = medians(cells), medians(cells, True, True)
    a = report(raw, 'A', guard, area)
    d = report(cut, 'D', guard, area)
    assert set(d) <= set(a)
    days = {p[0][0] for p in d}
    pairs = {p[:3] for p in d}
    c, cov = Thinning(raw, cut).moments(d)
    print('gains/losses/unchanged', *[sum(sgn(d[p], a[p]) == s for p in d) for s in (1, -1, 0)])
    print('A | dates | files | B | C | D | SD(C draw) | A-B | B-C | C-D')
    for pooled in (False, True):
        start = mean(a, pooled=pooled)
        old_days = mean(a, [p for p in a if p[0][0] in days], pooled)
        old_pairs = mean(a, [p for p in a if p[:3] in pairs], pooled)
        b, m, last = mean(a, d, pooled), mean(c, pooled=pooled), mean(d, pooled=pooled)
        var = variance(cov, weights(d, pooled))
        assert start-last == (start-b)+(b-m)+(m-last)
        print('pool' if pooled else 'date',
              *[f'{float(x):.8f}' for x in (start, old_days, old_pairs, b, m, last, sqrt(var),
                                           start-b, b-m, m-last)])
    def check(day):
        at = {p for p in a if p[0][0] != day}
        dt = {p for p in d if p[0][0] != day}
        aa, bb, dd = mean(a, at), mean(a, dt), mean(d, dt)
        return aa-dd, aa-bb, (aa-bb)-(aa-dd)/2
    original = check(None)
    counts = Counter(k[0][0] for k in a)
    omit = {day: check(day) for day in sorted(counts)}
    print('deletions A-D | A-B | half-fall margin',
          *[f'{float(min(x)):+.7f} to {float(max(x)):+.7f}' for x in zip(*omit.values())])
    if verbose:
        print('post-score summaries')
        if all(total > 0 for total, _, _ in omit.values()):
            share = [lost/total for total, lost, _ in omit.values()]
            print('deletion share', float(min(share)), float(max(share)))
        variance_by_day = Counter()
        w = weights(d)
        for (i, j), value in cov.items():
            assert i[0][0] == j[0][0]
            variance_by_day[i[0][0]] += (1 if i == j else 2)*w[i]*w[j]*value
        if variance_by_day.total():
            top = max(variance_by_day, key=variance_by_day.get)
            print('variable dates and largest variance share',
                  sum(v > 0 for v in variance_by_day.values()), top,
                  float(variance_by_day[top]/variance_by_day.total()))
        missing = [p for p in a if p[0][0] not in days]
        if missing:
            print('omitted dates, equal-date agreement', len(counts)-len(days), mean(a, missing))
        big = max(counts, key=counts.get)
        print('largest A date by tests', big, counts[big], 'omitted', *map(float, omit[big]))
        example = next((k for k in d if d[k] != a[k]), None)
        if example:
            visit, x, y, u, v = example
            print('changed', *visit, x, y, u, v, a[example], '->', d[example])
            for e in signs(example):
                print('file medians before and after', *[median(cells[k]) for cells in (raw, cut) for k in e])
    return (len(days), all(total > 0 and margin >= 0 for total, _, margin in
                           [original, *omit.values()]), original[1] > 0)


def main(path):
    simple_check()
    rows = read(path)
    for later in (False, True):
        print('\nT-3340 later copies' if later else '\nT-1882 exact repeat groups')
        cells = select(rows, later)
        print('all forms')
        n, holds, _ = analyse(cells, verbose=True)
        print('different counts')
        m, _, guard = analyse(cells, guard=True)
        verdict = 'candidate' if holds and guard else 'miss'
        print('sensitivity' if later else 'primary', verdict if n >= 10 and m >= 5 else 'inconclusive')
        if not later:
            report(medians(cells, clean=True), 'clean only')
            report(medians(cells, confident=True), 'confidence only')
        for area in ('BAL', 'HEL'):
            print(area)
            analyse(cells, area=area)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('csv', type=Path)
    main(parser.parse_args().csv)
