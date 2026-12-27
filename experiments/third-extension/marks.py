"""Inputs and exact path checks. Indices always refer to the selected tag list."""
import csv
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

U = 10**16  # ticks per millisecond
CENTERS = {2092: -14497664000 * (U // 10000), 2173: -14496740074 * (U // 10000)}
COUNTS = {  # exact M1/M2/M3 independently replayed at #3349, 722ca1f
    '2092_full': (161, 170, 171), '2092_isolated': (157, 163, 165),
    '2173_full': (267, 305, 308), '2173_isolated': (252, 284, 286)}
WIDTHS = (10, 25, 100, 500, None)
CSV = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
JOINT = 'f879d363f5ad3f726315e655a7779df3ff17bfbf8d63e02fb57569f0ec29ea9f'
BOUNDS = '4d9700e5434d4e63d53a917cd80eb5cd9b0d8ae616a2f9e9bdb600ffa8bcf851'


def checked(path, digest):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError('Unexpected SHA-256 for input')
    return raw


def cases(path):
    checked(path, CSV)
    with open(path, newline='', encoding='utf-8-sig') as f:
        rows = dict(enumerate(csv.DictReader(f), 2))
    streams = {}
    for tag in ('sw090a', 'sw090b'):
        records = []
        for number, row in rows.items():
            if row['Tag'] != tag:
                continue
            t = Fraction(row['TsTo'])
            for k in range(int(row['nClicks'])):
                if k:
                    raw = row.get(f'ICI{k}')
                    if not raw or raw.lower().strip('+-') in ('inf', 'infinity', 'nan'):
                        break
                    gap = Fraction(raw)
                    if gap <= 0:
                        break
                    t += gap
                ticks = t*1000*U
                assert ticks.denominator == 1
                records.append((int(ticks), number, k))
        streams[tag] = sorted(records)

    def view(h, isolated):
        r = rows[h]
        data = streams[r['Tag']]
        marks = [(t, i) for t, i, _ in data
                 if (rows[i]['REC'], rows[i]['Bout']) == (r['REC'], r['Bout'])
                 and (not isolated or all(i == j or abs(t-s) > U for s, j, _ in data))]
        return tuple(zip(*marks))

    for left, right in ((2092, 2377), (2173, 2460)):
        for mask in ('full', 'isolated'):
            (a, ar), (b, br) = (view(h, mask == 'isolated') for h in (left, right))
            yield f'{left}_{mask}', a, b, ar, br, CENTERS[left]


def compatible(a, b, x, y):
    i, j = x
    p, q = y
    da, db = a[i]-a[p], b[j]-b[q]
    return i != p and j != q and 1000*abs(da-db) <= 2000*U+3*abs(da+db)


def check(a, b, groups, k, size):
    assert len(groups) == k
    used = [p for g in groups for p in g]
    assert all(type(i) == type(j) == int and 0 <= i < len(a) and 0 <= j < len(b)
               for i, j in used)
    assert len({i for i, _ in used}) == len({j for _, j in used}) == len(used) == size
    assert all(compatible(a, b, x, y) for g in groups for x, y in combinations(g, 2))


def omissions(a, b, groups):
    return tuple(tuple(sorted(set(range(len(side)))-{p[k] for g in groups for p in g}))
                 for k, side in enumerate((a, b)))


def stored(directory, name, a, b, c):
    saved = json.loads(checked(Path(directory)/'joint.json', JOINT))[name]
    tables = json.loads(checked(Path(directory)/'bounds.json', BOUNDS))
    _, f, m3 = COUNTS[name]
    check(a, b, saved['three'], 3, m3)
    check(a, b, saved['two'], 2, f)
    keep = {}
    for source in ('joint', '25', '100', '500'):
        if source == 'joint':
            g = saved['two']
        else:
            g = tables[f'{name}_{source}_2'][0]
            check(a, b, g, 2, sum(map(len, g)))
            assert all(abs(b[j]-a[i]-c) <= int(source)*U for path in g for i, j in path)
            if sum(map(len, g)) != f:
                continue
        key = omissions(a, b, g)
        if key not in keep:
            keep[key] = source
            yield source, g, key


if not __debug__:
    raise RuntimeError('Enable Python assertions.')
