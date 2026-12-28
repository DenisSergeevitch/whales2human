"""T-3812. Recount T-858 Mediterranean results and separate two effects of duplicates."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import date
from fractions import Fraction
from functools import cache
from itertools import combinations
from math import comb, prod
from pathlib import Path
from statistics import mean


def read(path, digest):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f'Unexpected input at {path.name}')
    return csv.DictReader(data.decode('utf-8-sig').splitlines())


def extract(src):
    repeats = Path(__file__).resolve().parents[1] / 'mediterranean-repeats' / 'repeats.csv'
    listed = read(repeats, '0f34c98b8612eed9cfc97fcc1763d85d16cc21f074acf42617eaa659a44f18c7')
    pairs = [(int(r['first']), int(r['second'])) for r in listed]
    drop = {y for _, y in pairs}
    assert len(drop) == len(pairs) == 33
    rows = read(src, '67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71')
    valid = {}
    for r in rows:
        key, n = int(r['codanum']), int(r['nclicks'])
        if r['codatype'] in ('', 'NA') or min(float(r[f'ICI{i}']) for i in range(1, n)) <= 0:
            continue
        day = date(*(int(r[k]) for k in ('year', 'month', 'day')))
        file = r['loc'], r['grpvar'], r['file']
        assert key not in valid
        valid[key] = (day, file, n, r['socunit'], r['codatype'])
    assert all(valid[x][2] == valid[y][2] for x, y in pairs)
    fives = [(x, y) for x, y in pairs if valid[x][2] == 5]
    print('valid, later, repeated fives, distinct keys or labels among those',
          len(valid), len(drop), len(fives), sum(valid[x] != valid[y] for x, y in fives))
    return valid, drop


def sample(valid, drop, all_sizes=False, units=False):
    cells = defaultdict(lambda: defaultdict(list))
    for num, (day, file, n, unit, kind) in valid.items():
        if num in drop or (not all_sizes and n != 5):
            continue
        if units and (file[0] != 'HEL' or not unit):
            continue
        cells[day, unit if units else file[0], n][file].append(kind)
    return {k: {name: tuple(a) for name, a in block.items()} for k, block in cells.items()}


@cache
def score(a, k):
    n = len(a)
    if n < k:
        raise ValueError('Cannot draw enough codas to separate effects')
    if k == 2:
        q = mean(Fraction(u != v) for u, v in combinations(a, 2))
        assert q == 1 - Fraction(sum(comb(v, 2) for v in Counter(a).values()), comb(n, 2))
        return q
    # Probability of missing each label in k successive draws.
    return sum(1 - prod(Fraction(n-v-i, n-i) for i in range(k)) for v in Counter(a).values())


def panel(order, labels, minimum=2, k=2, ratio=1):
    days = defaultdict(list)
    pairs = set()
    kept = set()
    ties = 0
    for key, files in order.items():
        values = []
        qualifying = [f for f in files if len(files[f]) >= minimum]
        for a, b in combinations(sorted(qualifying, key=lambda f: len(files[f])), 2):
            if len(files[a]) == len(files[b]):
                ties += 1
                continue
            if len(files[b]) < ratio * len(files[a]):
                continue
            pairs.add((key, a, b))
            kept.update(((key, a), (key, b)))
            values.append((score(labels[key][b], k), score(labels[key][a], k)))
        if values:
            days[key[0]].append(tuple(map(mean, zip(*values))))
    matrix = {d: tuple(map(mean, zip(*rows))) for d, rows in days.items()}
    big, small = map(mean, zip(*matrix.values()))
    gaps = {d: a - b for d, (a, b) in matrix.items()}
    print(len(gaps), len(pairs), *(f'{float(x):.8f}' for x in (big, small, big-small)))
    return gaps, pairs, kept, ties, sum(map(len, days.values()))


def main_check(cells, result):
    gaps, _, kept, ties, strata = result
    years = {d.year for d in gaps}
    assert len(gaps) >= 12 and len(years) >= 3
    counts = [len(a) for files in cells.values() for a in files.values()]
    print('fives, groups, used fives, singletons, ties, strata used, strata total',
          sum(counts), len(counts), sum(len(cells[k][f]) for k, f in kept),
          counts.count(1), ties, strata, len(cells))
    print('years, wins, ties, losses', len(years),
          *(sum((x > 0)-(x < 0) == s for x in gaps.values()) for s in (1, 0, -1)))
    for name, key in [('date', lambda d: d), ('year', lambda d: d.year)]:
        omit = [mean(v for d, v in gaps.items() if key(d) != g) for g in set(map(key, gaps))]
        print(name, 'omissions', f'{float(min(omit)):+.8f}', f'{float(max(omit)):+.8f}')
    print('primary', 'pass' if mean(gaps.values()) >= Fraction(1, 20) and min(omit) > 0 else 'miss')


def switches(first, last):
    print('minimum five, order labels')
    table = {}
    versions = (first, last)
    for i, j in [(0, 0), (1, 0), (0, 1), (1, 1)]:
        print(i, j, end=' ')
        gaps, pairs, *_ = panel(versions[i], versions[j], minimum=5)
        table[i, j] = mean(gaps.values())
        if i == j == 0:
            before, old = pairs, gaps
        elif i == j == 1:
            after, new = pairs, gaps
    for day in sorted(old.keys() | new.keys()):
        if old.get(day) != new.get(day):
            print('changed', day, *(float(v[day]) if day in v else None for v in (old, new)))
            for cells in versions:
                sizes = sorted(sorted(Counter(a).values()) for key, files in cells.items()
                               if key[0] == day for a in files.values() if len(a) >= 5)
                print('eligible file counts by type', sorted(sizes, key=sum))
    rev = sum((key, y, x) in after for key, x, y in before)
    print('same, reversed, lost, added', len(before & after), rev,
          len(before - after)-rev, len(after - before)-rev)
    fall = table[0, 0] - table[1, 1]
    order = (table[0, 0] - table[1, 0] + table[0, 1] - table[1, 1])/2
    labels = (table[0, 0] - table[0, 1] + table[1, 0] - table[1, 1])/2
    assert fall == order + labels
    print('drop from order, labels, both', *map(float, (order, labels, fall)))
    print('ordering accounts for more than half', order > fall/2)


if __name__ == '__main__':
    rows, later = extract(Path(sys.argv[1]))
    versions = []
    for drop in (set(), later):
        print('removed', len(drop), 'dates pairs larger smaller gap')
        cells = sample(rows, drop)
        versions.append(cells)
        for name, cfg in [('main', {}), ('twice', {'ratio': 2}), ('three', {'minimum': 3}),
                          ('five', {'minimum': 5}), ('draw-five', {'minimum': 5, 'k': 5})]:
            print(name, end=' ')
            result = panel(cells, cells, **cfg)
            if name == 'main':
                main_check(cells, result)
        for name, cfg in [('all', {'all_sizes': True}), ('units', {'units': True})]:
            print(name, end=' ')
            extra = sample(rows, drop, **cfg)
            panel(extra, extra)
    switches(*versions)
