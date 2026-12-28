"""Reverse interval recursion for timing repairs. No data are written."""
from collections import Counter
import csv
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np

TICK = 10**9
INF = 10**15
HASH = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'


def split(path, register):
    if sha256(path.read_bytes()).hexdigest() != HASH:
        raise ValueError('Check S19A version')
    with register.open(encoding='utf-8-sig', newline='') as f:
        links = [(row['date'], 'sw'+tags[0][5:]) for row in csv.DictReader(f)
                 if (tags := [s for s in row['views'].split()
                             if s.startswith('S19A:')])]
    assert len({d for d, tag in links}) == len(links) == 14
    tables = {tag: [] for d, tag in links}
    with path.open(encoding='utf-8-sig', newline='') as f:
        for x in csv.DictReader(f):
            if x['Tag'] in tables:
                tables[x['Tag']].append((Decimal(x['TsTo']), x['REC'],
                                         Decimal(x['Focal'])))
    days = []
    for day, tag in links:
        freq = Counter(t for t, rec, x in tables[tag])
        pieces = []
        prev = None
        for t, rec, x in sorted(tables[tag]):
            if freq[t] != 1 or x not in (0, 1):
                prev = None
                continue
            if prev is None or rec != prev[1]:
                pieces.append((None, []))
            elif t-prev[0] > 10:
                ratio = Fraction(t-prev[0])/10
                pieces.append(((ratio.numerator-1)//ratio.denominator, []))
            pieces[-1][1].append(int(x))
            prev = (t, rec)
        days.append(pieces)
    return days


def changes(w):
    return sum(a != b for a, b in zip(w, w[1:]))


def summaries(pieces, start, cap, mode):
    """Incrementally enumerate attainable interval endings."""
    word, req, lengths, cost, free = [], [[], []], [], 0, set()
    for stop in range(start, len(pieces)):
        n, w = pieces[stop]
        if stop > start:
            if n is None or mode == 'fixed' or (mode == 'single' and n > 1):
                break
            if mode == 'cheap':
                n = 1
            cost += n
            if cost > cap:
                break
            if mode != 'relax' and word[-1] == w[0]:
                req[w[0]].append(n)
            lengths.append(n)
        if len(w) > 1:
            free.update(w)
        word.extend(w)
        allow = free | {word[0], word[-1]} if mode == 'single' else set(word)
        yield stop+1, len(word), sum(word), changes(word), cost, [
            sorted(a, reverse=True) for a in req], allow


def regions(m, cost, req, allow, single):
    """Intervals of attainable inserted ones and their extra switch cost."""
    extra = m-cost
    low, high = sum(req[1]), m-sum(req[0])
    left = low+(extra if 0 not in allow else 0)
    right = high-(extra if 1 not in allow else 0)
    yield left, right, 0
    if len(allow) == 1:
        # Put the missing free role at an outer end for one extra switch.
        yield low, high, 1
    # Change a mandatory slot between equal endpoints at cost two.
    # No need to relax both ends of a count interval for the same target.
    for bit, demand in enumerate(req):
        moved = 0
        for count, k in enumerate(demand, 1):
            moved += k
            if bit:
                yield left-moved, right, 2*count
                if len(allow) == 1:
                    yield low-moved, high, 2*count+int(single)
            else:
                yield left, right+moved, 2*count
                if len(allow) == 1:
                    yield low, high+moved, 2*count+int(single)


def choices(n, b, s, cost, req, allow, cap, single):
    m = np.arange(cost, cap+1, dtype=np.int64)
    size = m+n
    ans = np.full(cap+1, INF, dtype=np.int64)
    for left, right, switches in regions(m, cost, req, allow, single):
        ones = np.maximum(b+left, np.minimum(b+right, size//2))
        value = (s+switches)*TICK-(2*ones*(size-ones)*TICK)//size
        ans[cost:] = np.minimum(ans[cost:], value)
    return ans


def local_exact(meta, m, single):
    n, b, s, cost, req, allow = meta
    size = n+m
    options = []
    for left, right, ds in regions(m, cost, req, allow, single):
        u = max(b+left, min(b+right, size//2))
        options.append(s+ds-Fraction(2*u*(size-u), size))
    return min(options)


def loose(m):
    # All unanchored pieces can be replaced by one balanced pair of runs.
    return 0 if m == 0 else min(0, 1-Fraction(2*(m//2)*(m-m//2), m))


def solve(pieces, cap, mode):
    # dp[i,h,m] covers all pieces from i on with budget ceilings h for
    # whether one join remains (mode one), and m for the total omissions.
    size = len(pieces)
    hmax = int(mode == 'one')
    dp = np.full((size+1, hmax+1, cap+1), INF, dtype=np.int64)
    dp[size, :, :] = [-int(-loose(m)*TICK) for m in range(cap+1)]
    single = mode == 'single'
    add = np.arange(cap+1)
    indexing = np.arange(cap+1)[:, None]-add
    valid = indexing >= 0
    indexing[~valid] = 0
    for i in reversed(range(size)):
        for end, *meta in summaries(pieces, i, cap, mode):
            j = (end-i-1)*hmax
            if j > hmax:
                break
            c = choices(*meta, cap, single)
            for h in range(j, hmax+1):
                rest = dp[end, h-j][indexing]
                val = rest+c
                val[~valid] = INF
                dp[i, h] = np.minimum(dp[i, h], val.min(axis=1))
    top = dp[0, hmax]
    assert np.all(np.diff(top) <= 0)

    def verify(m):
        h, i, total, joined, forced, start = hmax, 0, Fraction(0), 0, 0, m
        while i < size:
            for end, *meta in summaries(pieces, i, m, mode):
                j = (end-i-1)*hmax
                if j > h:
                    break
                cost = choices(*meta, m, single)
                hit = np.flatnonzero(cost+dp[end, h-j, m::-1] == dp[i, h, m])
                if hit.size:
                    k = int(hit[0])
                    total += local_exact(meta, k, single)
                    joined += end-i-1
                    forced += meta[3]
                    i, m, h = end, m-k, h-j
                    break
            else:
                raise ValueError('No attaining allocation')
        total += loose(m)
        assert 0 <= top[start]-total*TICK < size+1
        return float(total), joined, forced, m

    return top, verify


def report(pieces, cap, bad):
    for mode in ('fixed', 'actual', 'one', 'cheap', 'single', 'relax'):
        scores, verify = solve(pieces, cap, mode)
        u = int(np.flatnonzero(scores <= 0)[0])
        assert scores[u-1] > len(pieces)+1
        a, b = verify(u-1), verify(u)
        print(mode, 'failure', u, 'before and at %.9f %.9f' % (a[0], b[0]),
              'joins', b[1], 'mandatory', b[2], 'unanchored budget', b[3])
        if mode == 'fixed':
            assert u == cap
        if mode == 'actual':
            safe = np.flatnonzero(scores > 4*bad*TICK+len(pieces)+1)
            print('simple guarantee', bad, 'bad rows', safe[-1], 'omissions')


def main(path, register):
    days = split(path, register)
    pieces = sum(days, [])
    def n(d):
        return sum(len(w) for k, w in d)
    index = max(range(len(days)), key=lambda i: n(days[i]))
    assert (len(pieces), n(pieces), sum(changes(w) for k, w in pieces)) == (
        221, 2888, 1278)
    for p, cap, bad in [(pieces, 211, 28),
                        (sum(days[:index]+days[index+1:], []), 120, 16)]:
        print('rows', n(p), 'blocks', len(p), 'time gaps',
              sum(k is not None for k, w in p))
        report(p, cap, bad)


if __name__ == '__main__':
    main(Path(sys.argv[1]), Path(sys.argv[2]))
