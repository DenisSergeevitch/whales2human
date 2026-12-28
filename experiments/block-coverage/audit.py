"""Whole-block checks with a common blind spot within each reviewer."""
from collections import Counter
import csv
from decimal import Decimal as D
from fractions import Fraction as F
from hashlib import sha256
from math import comb, exp, fsum
from pathlib import Path
import sys

DIGEST = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
LIMIT = F(1, 20)
HALF = F(1, 2)


def panel(path, register):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError('check the original S19A version')
    with register.open(encoding='utf-8-sig', newline='') as f:
        keep = [(row['date'], 'sw'+tags[0]) for row in csv.DictReader(f)
                if (tags := [z[5:] for z in row['views'].split()
                             if z.startswith('S19A:')])]
    assert len({k[0] for k in keep}) == len(keep) == 14
    with path.open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    days = []
    for _, tag in keep:
        items = sorted((D(r['TsTo']), r['REC'], D(r['Focal']))
                       for r in rows if r['Tag'] == tag)
        freq = Counter(t for t, _, _ in items)
        day = []
        prev = None
        for t, rec, x in items:
            if x not in (0, 1) or freq[t] != 1:
                prev = None
                continue
            if prev is None or t-prev[0] > 10 or rec != prev[1]:
                day.append([])
            day[-1].append(int(x))
            prev = t, rec
        assert day
        days.append(day)
    words = sum(days, [])
    assert (len(words), sum(map(len, words)), sum(map(switches, words))) == (
        221, 2888, 1278)
    return days


def switches(word):
    return sum(x != y for x, y in zip(word, word[1:]))


def score(w, extra=0):
    """For extra > 0 append one run of zeros and one of ones, extra each."""
    n = len(w) + 2*extra
    if not n:
        return F(0)
    b = sum(w) + extra
    s = switches(w) + (1 + (w[-1] if w else 0) if extra else 0)
    return F(s, n) - F(2*b*(n-b), n*n)


def needed(t, u):
    if t <= 0:
        return 0
    loss = 0
    for i, a in enumerate(sorted(u, reverse=True), 1):
        loss += a
        if loss > t:
            return i
    raise ValueError('unreachable')


def loads(m, r):
    lo, h = divmod(m, r)
    return [lo+1]*h + [lo]*(r-h)


def risk(n, k, m, r, c):
    """Exact largest clean probability with balanced reviewer loads."""
    if r == n:
        return F(sum(comb(m, i)*comb(n-m, k-i)*(1-c)**i
                     for i in range(k+1)), comb(n, k))
    lo, h = divmod(m, r)
    d, a = c.denominator, c.numerator
    num = 0
    for i in range(h+1):
        for j in range(r-h+1):
            inspected = i*(lo+1) + j*lo
            num += (comb(h, i)*comb(r-h, j)*a**(i+j)*(d-a)**(r-i-j)
                    * comb(n-inspected, k))
    return F(num, (d**r)*comb(n, k))


def boundary(n, k, r, c):
    lo, hi = 0, n+1
    while lo < hi:
        m = (lo+hi)//2
        if risk(n, k, m, r, c) > LIMIT:
            lo = m+1
        else:
            hi = m
    if lo > n:
        assert risk(n, k, n, r, c) > LIMIT
        return None
    assert risk(n, k, lo, r, c) <= LIMIT
    assert lo == 0 or risk(n, k, lo-1, r, c) > LIMIT
    return lo


def overview(days, weighting):
    words = sum(days, [])
    weight = [dict(block=F(1), day=F(1, len(day)), listed=F(len(w)))[weighting]
              for day in days for w in day]
    g = list(map(score, words))
    t = sum(v*x for v, x in zip(weight, g))
    u = [v*(x+HALF) for v, x in zip(weight, g)]
    order = sorted(range(len(words)), key=u.__getitem__, reverse=True)
    daily, i = [], 0
    for day in days:
        daily.append(sum(u[i:i+len(day)]))
        i += len(day)
    k = needed(t, u)
    bad = set(order[:k])
    print(weighting, 'T %.9f mean %.9f' % (t, t/sum(weight)),
          'K', k, 'days', needed(t, daily))
    if t <= 0:
        print('already nonpositive')
        return
    residual = t-sum(u[i] for i in bad)
    assert residual < 0 <= residual+u[order[k-1]]
    print('residual at K-1 and K %.9f %.9f' % (residual+u[order[k-1]], residual))
    length = 1
    while True:
        exposed = sum(weight[i]*score(w, length if i in bad else 0)
                      for i, w in enumerate(words))
        if exposed <= 0:
            break
        length *= 2
    print('two runs of', length, 'per faulty block give %.9f' % exposed)
    n = len(words)
    for c in (HALF, F(3, 4), F(1)):
        m = [boundary(n, k, r, c) for r in [*range(1, 17), n]]
        print('sensitivity', c, 'min m for 1..16 and N', *(
            '-' if x is None else x for x in m))
        for r, count in [(8, m[7]), (n, m[-1])]:
            print('r', r, 'cap two',
                  count if count is not None and count <= 2*r else '-')
            if count is not None:
                print('m-1 %.10f m %.10f' % (
                    risk(n, k, count-1, r, c), risk(n, k, count, r, c)),
                    'expected listed starts %.3f' %
                    (count*sum(map(len, words))/n))
        if weighting == 'block':
            p = [(1-exp(-3*float(v/t)))/float(c) for v in u]
            if max(p) > 1:
                print('independent block design unavailable')
                continue
            prod = 1.
            for i in bad:
                prod *= 1-p[i]
            print('NEGEXP expected blocks %.6f starts %.6f' % (
                fsum(p), fsum(y*len(w) for y, w in zip(p, words))))
            print('independent upper %.8f single shared reviewer %.8f' % (
                exp(-3), 1-float(c)*(1-prod)))


def main(path, register):
    data = panel(path, register)
    largest = max(range(len(data)), key=lambda i: sum(map(len, data[i])))
    for days in (data, data[:largest]+data[largest+1:]):
        words = sum(days, [])
        g = list(map(score, words))
        print('dates', len(days), 'blocks', len(words),
              'starts', sum(map(len, words)),
              'sign counts + 0 -', sum(x > 0 for x in g), g.count(0),
              sum(x < 0 for x in g))
        for weighting in ('block', 'day', 'listed'):
            overview(days, weighting)


if __name__ == '__main__':
    main(Path(sys.argv[1]), Path(sys.argv[2]))
