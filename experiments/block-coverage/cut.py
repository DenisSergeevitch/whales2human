"""Equal-block design after tag removal. Python 3.12 standard library only."""
import csv
from collections import Counter, defaultdict
from fractions import Fraction as Q
from functools import lru_cache
from hashlib import sha256
from io import StringIO
from itertools import accumulate
from math import comb
from pathlib import Path
import sys


def load(path, source):
    b = Path(path).read_bytes()
    if not source:
        b = b.replace(b'\r\n', b'\n')
    digest = ('17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
              if source else '16a38e8f5d8e0ef949f0e34f414115845ad055e6be3b91fde8ac12c2fe9fea21')
    if sha256(b).hexdigest() != digest:
        raise ValueError('Check input release')
    return csv.DictReader(StringIO(b.decode('utf-8-sig')))


def cases(source, register):
    bytag = defaultdict(list)
    for row in load(source, True):
        x = Q(row['Focal']) if row['Focal'] else None
        bytag[row['Tag']].append((Q(row['TsTo']), row['REC'], x))
    days = {}
    for row in load(register, False):
        tags = [z.split(':')[1] for z in row['views'].split() if z.startswith('S19A:')]
        if tags:
            (t,) = [t for t in bytag if t.endswith(tags[0])]
            assert row['date'] not in days
            days[row['date']] = t
    assert len(days) == 14
    (affected,) = [t for t, rows in bytag.items() if sum(x == 1 for _, _, x in rows) == 50
                   and Counter(x for v, _, x in rows if v >= 30625) == {0: 34, 1: 25}]
    for mode in ('original', 'remove25', 'remove59'):
        blocks = []
        for tag in days.values():
            freq = Counter(t for t, _, _ in bytag[tag])
            last = None
            for t, rec, x in sorted(bytag[tag], key=lambda item: item[0]):
                cut = (tag == affected and t >= 30625 and mode != 'original' and
                       (mode == 'remove59' or x == 1))
                if cut or x not in (0, 1) or freq[t] != 1:
                    last = None
                else:
                    if last is None or rec != last[1] or t-last[0] > 10:
                        blocks.append([])
                    blocks[-1].append(int(x))
                    last = t, rec
        yield mode, blocks


def balance(a, b):
    return [(a//8+int(i < a%8), b//8+int(i >= 8-b%8)) for i in range(8)]


@lru_cache(maxsize=None)
def sight(x, y):
    people = balance(x, y)
    table = Counter()
    for vector in range(256):
        active = [row for i, row in enumerate(people) if (vector >> i) & 1]
        a = sum(p for p, q in active)
        b = sum(q for p, q in active)
        table[a, b] += 1
    return table


def cost(n, m, x, y, i, j):
    return Q(sum(w*comb(n-a, i)*comb(m-b, j) for (a, b), w in sight(x, y).items()),
             256*comb(n, i)*comb(m, j))


def placements(n, m, x, y, i, j):
    # Independently allocate defects to reviewers and to the unused remainder.
    table = {(0, 0): 1}
    for l, (a, b) in enumerate(balance(x, y)+[(n-x, m-y)]):
        after = Counter()
        for (u, v), z in table.items():
            for d in range(min(i-u, a)+1):
                for e in range(min(j-v, b)+1):
                    weight = comb(a, d)*comb(b, e)
                    if l < 8 and d+e == 0:
                        weight *= 2
                    after[u+d, v+e] += weight*z
        table = after
    return Q(table[i, j], 256*comb(n, i)*comb(m, j))


def report(args):
    n, m, x, y, i, j = args
    bound = cost(*args)
    assert bound == placements(*args)
    print('  inspect', x, y, 'worst pair', i, j, 'risk', f'{float(bound):.9f}',
          'within .05', 20*bound <= 1)


def run(mode, blocks):
    score = []
    for w in blocks:
        n, b = len(w), sum(w)
        s = sum(x != y for x, y in zip(w, w[1:]))
        score.append(Q(n*s-2*b*(n-b), n*n))
    score.sort(reverse=True)
    total = sum(score)
    n = sum(q > 0 for q in score)
    m = len(score)-n
    sums = list(accumulate((q+Q(1, 2) for q in score), initial=Q()))
    k = next(i for i, v in enumerate(sums) if v > total)
    possible = [(i, j) for i in range(n+1) for j in range(m+1)
                if sums[i]+sums[n+j]-sums[n] > total and
                (i == 0 or sums[i-1]+sums[n+j]-sums[n] <= total) and
                (j == 0 or sums[i]+sums[n+j-1]-sums[n] <= total)]
    assert min(i+j for i, j in possible) == k
    print(mode, '| rows', sum(map(len, blocks)), '| strata', n, m,
          '| score', f'{float(total):.8f}', '| K', k, '| minimal pairs', len(possible))
    uniform = next(x for x in range(n+m+1) if 20*cost(n+m, 0, x, 0, k, 0) <= 1)
    print('  minimum uniform', uniform)
    for x in sorted({uniform-1, uniform, 102}):
        report((n+m, 0, x, 0, k, 0))

    def worst(x, y):
        return max((cost(n, m, x, y, i, j), i, j) for i, j in possible)

    _, i, j = worst(42, 40)
    print('  original split')
    report((n, m, 42, 40, i, j))
    previous = None
    for b in range(n+m+1):
        solutions = [(worst(x, b-x), x) for x in range(max(0, b-m), min(n, b)+1)]
        (risk, u, v), x = min(solutions)
        if 20*risk <= 1:
            print('  minimum balanced split', b,
                  '| all passing', [(x, b-x) for (p, _, _), x in solutions if 20*p <= 1])
            report(previous)
            report((n, m, x, b-x, u, v))
            break
        previous = (n, m, x, b-x, u, v)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    for case in cases(*sys.argv[1:]):
        run(*case)
