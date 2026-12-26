"""Read marked times exactly. Reuse the #3302 timing mask, ignoring pulse readings."""
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import product
from pathlib import Path
import csv

S = 10**16  # integer units per ms
DEN = 8000*S  # integer units of a threshold on per-mark uncertainty
FIRST = ((2092, 2377), (2173, 2460))
TAGS = ('sw090a', 'sw090b')


def read(path, digest):
    assert sha256(path.read_bytes()).hexdigest() == digest
    with path.open(encoding='utf-8-sig', newline='') as src:
        return list(csv.DictReader(src))


def time(s):
    y = Fraction(s)*1000*S
    assert y.denominator == 1
    return int(y)


def raw(directory):
    root = Path(directory)
    data = read(root/'S19A/dswp-2014-2016-retagged-maor-2025.csv',
                '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    pairs = read(root/'pairs.csv', '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
    ids = []
    for r in pairs:
        if r['table'] == 'S19A' and {r['tag'], r['other_tag']} == set(TAGS):
            z = int(r['line']), int(r['other_line'])
            ids.append(z if r['tag'] == TAGS[0] else z[::-1])
    count = Counter(i for pair in ids for i in pair)
    rows, blocks, streams = {}, {}, defaultdict(list)
    for i, row in enumerate(data, 2):
        if row['Tag'] not in TAGS:
            continue
        blocks[i] = row['Tag'], row['REC'], row['Bout']
        t = time(row['TsTo'])
        rows[i] = []
        for k in range(int(row['nClicks'])):
            if k:
                gap = Decimal(row.get(f'ICI{k}') or 0)
                if not gap.is_finite() or gap <= 0:
                    break
                t += time(gap)
            rows[i].append(t)
            streams[row['Tag']].append((t, i, k))
    return rows, blocks, streams, [(i, j) for i, j in ids if count[i] == count[j] == 1]


def sample(data, radius=1, minimum=1):
    rows, blocks, streams, links = data
    bad = set()
    for seq in streams.values():
        seq.sort()
        for p, (t, i, k) in enumerate(seq):
            m = p+1
            while m < len(seq) and seq[m][0]-t <= radius*S:
                _, j, l = seq[m]
                if i != j:
                    bad.update(((i, k), (j, l)))
                m += 1
    for a, b in FIRST:
        kept, counts = {}, {}
        for i, j in sorted(links):
            if (blocks[i], blocks[j]) != (blocks[a], blocks[b]):
                continue
            x, y = rows[i], rows[j]
            offsets = [(k, l) for k, l in product(range(len(x)), range(len(y)))
                       if abs(x[k]-x[0]-y[l]+y[0]) <= S]
            left, right = map(Counter, zip(*offsets))
            seq = [(x[k], y[l]) for k, l in offsets if left[k] == right[l] == 1
                   and (i, k) not in bad and (j, l) not in bad]
            counts[i] = len(seq)
            if len(seq) >= minimum:
                kept[i] = seq
        print('mask', radius, minimum, 'first', a, 'linked used clicks', len(counts),
              len(kept), sum(map(len, kept.values())), 'below 3',
              [(i, n) for i, n in counts.items() if n < 3])
        yield a, kept


def overlap(x, y):
    return all(max(x[0][k], y[0][k]) < min(x[-1][k], y[-1][k]) for k in (0, 1))


def terms(x, y, rate):
    # Center and radius of the allowed shift, in units of 1/(2000*S) ms.
    delta = 2000*((y[1]-y[0])-(x[1]-x[0]))
    return delta, rate*abs(sum(x)-sum(y))


def threshold(x, y, rate):
    delta, width = terms(x, y, rate)
    return max(0, abs(delta)-width)
