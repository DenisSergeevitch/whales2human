"""Independent pool reader using decimal cumulative times and binary search."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from csv import DictReader
from decimal import Decimal, localcontext
from hashlib import sha256
from itertools import product
from pathlib import Path
from sys import maxsize

S = 10**16
TAGS = ('sw090a', 'sw090b')


def table(path, expected):
    assert sha256(path.read_bytes()).hexdigest() == expected
    with path.open(newline='', encoding='utf-8-sig') as stream:
        yield from DictReader(stream)


def read(data):
    """Return (time, CSV line, zero-based position) for every mark."""
    rows = table(data/'S19A/dswp-2014-2016-retagged-maor-2025.csv',
                 '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    views, marks, tags = {}, {}, defaultdict(list)
    with localcontext() as ctx:
        ctx.prec = 55
        for i, row in enumerate(rows, 2):
            tag = row['Tag']
            if tag not in TAGS:
                continue
            views[i] = tag, row['REC'], row['Bout']
            marks[i] = []
            t = Decimal(row['TsTo'])
            for k in range(int(row['nClicks'])):
                if k:
                    dt = Decimal(row.get(f'ICI{k}') or 0)
                    if not dt.is_finite() or dt <= 0:
                        break
                    t += dt
                stamp = t*1000*S
                assert stamp == int(stamp)
                marks[i].append((int(stamp), i, k))
            tags[tag].extend(marks[i])
    for stream in tags.values():
        stream.sort()

    def isolated(mark):
        t, i, _ = mark
        g = tags[views[i][0]]
        start, end = bisect_left(g, (t-S,)), bisect_right(g, (t+S, maxsize))
        return all(j == i for _, j, _ in g[start:end])

    links = []
    for z in table(data/'pairs.csv', '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b'):
        if z['table'] == 'S19A' and {z['tag'], z['other_tag']} == set(TAGS):
            i, j = int(z['line']), int(z['other_line'])
            links.append((i, j) if views[i][0] == TAGS[0] else (j, i))
    freq = Counter(i for pair in links for i in pair)
    for start, other in ((2092, 2377), (2173, 2460)):
        block = [sorted(m for i in views if views[i] == views[h] for m in marks[i])
                 for h in (start, other)]
        linked = []
        for i, j in sorted(links):
            if freq[i] != 1 or freq[j] != 1 or views[i] != views[start] or views[j] != views[other]:
                continue
            ref = marks[j][0][0]-marks[i][0][0]
            pool = [(a, b) for a, b in product(marks[i], marks[j]) if abs(b[0]-a[0]-ref) <= S]
            linked.extend((a, b) for a, b in pool if sum(x == a or y == b for x, y in pool) == 1
                          and isolated(a) and isolated(b))
        yield start, linked, block, [[m for m in side if isolated(m)] for side in block]
