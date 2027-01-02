"""Recompute the comparisons in the adjacent plan from the pinned release."""

from itertools import product
from hashlib import sha256
from pathlib import Path


def read(name, digest):
    data = (Path(__file__).resolve().parents[1] / name).read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(name)
    return data.decode("utf-8-sig").splitlines()


rows = read('ipi-bandlimit/result.txt',
            'eb7916d8a244102eed468d5cff89055caa458260d058d3e61ef01caa49bc62d9')


data = {}
for line in rows:
    f = line.split()
    if 'matches_14_7.4_16k' in f:
        site = f[0]
    elif len(f) == 10 and f[1] in ['own', 'rival']:
        data[site, f[0], f[1]] = tuple(map(int, (f[2], f[4], f[5])))


def bounds(n, a, b):
    # In a 2 by 2 table, choose the two discordant cells directly.
    counts = [x+y for x, y in product(range(a+1), range(b+1))
              if a-x == b-y and x+b <= n]
    assert min(counts) == abs(a-b) and max(counts) == min(a+b, 2*n-a-b)
    return min(counts), max(counts)


print('recording kind N narrow 16k | raw wide-stratified switch-stratified')
for site in ['Atlantic', 'Pacific', 'combined']:
    for kind in ['own', 'rival']:
        total = data[site, 'all', kind]
        print(site, kind, *total, end=' | ')
        for groups in [('all',), ('wide-match', 'wide-miss'), ('flip', 'no-flip')]:
            cells = [data[site, g, kind] for g in groups]
            assert tuple(map(sum, zip(*cells))) == total
            for g, cell in zip(groups, cells):
                assert tuple(map(sum, zip(data['Atlantic', g, kind],
                                          data['Pacific', g, kind]))) == data['combined', g, kind]
            low, high = map(sum, zip(*(bounds(*c) for c in cells)))
            print(f'{low}..{high}', end='' if groups[0] == 'flip' else ' ')
        print()
