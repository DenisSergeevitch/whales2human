"""T-789. Can the candidate REC labels account for exact shared audio?"""
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
from itertools import combinations
from math import ceil
from pathlib import Path
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from quietjoin_edges import DISPUTED, PIN, SEC, read, wham
from quietjoin_rival import candidates

PIN28 = '0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8'
FILES = range(476, 500)
LINKS = [(481, 493), (476, 491)]


def shared(x, y, frames):
    """A nonempty continuous overlap must contain one of the two starts."""
    for a, b, sign in [(x, y, 1), (y, x, -1)]:
        if min(len(a), len(b)) < frames:
            continue
        step = a.dtype.itemsize*a.shape[1]
        source, key = a.tobytes(), b[:frames].tobytes()
        start = 0
        while (pos := source.find(key, start)) >= 0:
            start = pos+1
            if pos % step:
                continue
            off = pos//step
            n = min(len(a)-off, len(b))
            if np.array_equal(a[off:off+n], b[:n]) and len(set(b[:n, 0])) >= 16:
                yield sign*off, n


def audio(wav):
    groups = wham.components(wav)
    for i, j in LINKS:
        rate, x = wham.pcm(wav, i)
        rate2, y = wham.pcm(wav, j)
        assert rate == rate2 and x.shape[1] == y.shape[1] == 2
        group, = [g for g in groups.values() if i in g]
        shift = group[j]-group[i]
        overlaps = set(shared(x, y, ceil(rate*.05)))
        print('samples', i, j, rate, len(x), len(y), shift, sorted(overlaps))
        assert {k for k, n in overlaps} == {shift}
    rate, x = wham.pcm(wav, 494)
    same = 0
    partners = []
    for i in range(1, 1502):
        if i == 494:
            continue
        rate2, y = wham.pcm(wav, i)
        if rate == rate2 and x.shape[1] == y.shape[1]:
            same += 1
            for shift, n in sorted(set(shared(x, y, ceil(rate*.05)))):
                partners.append((i, shift, n))
    print('494 compatible files, direct matches, T02 component', same, partners,
          [g for g in groups.values() if 494 in g])


def catalogue(table, wav):
    historical, calls = candidates(table)
    selected = {i+824 for i in FILES if i+824 in historical}
    result = Counter()
    for i in FILES:
        k = i+824
        if k not in selected:
            print('unavailable', i, k)
            continue
        duration, day = historical[k]
        rate, x = wham.pcm(wav, i)
        residual = len(x)*SEC-(SEC+duration)*rate
        hit = abs(residual) <= 2*SEC
        print('length', i, k, day, rate, residual/SEC, hit)
        result[(i < 488, hit)] += 1
    print('extension, fit', dict(result))
    selected.update(DISPUTED.values())
    dates = {int(r['codaNUM2018']): datetime.strptime(
             r['Date'].replace('-', '/'), '%d/%m/%Y').date()
             for r in read(table, PIN) if int(r['codaNUM2018']) in selected}
    return {k: (day, calls[k]) for k, day in dates.items()}


def full(path, dates):
    if sha256(path.read_bytes()).hexdigest() != PIN28:
        raise ValueError('Expected S28V rsos211737_si_002.xlsx')
    selected = defaultdict(list)
    with ZipFile(path) as f:
        strings = [''.join(e.itertext()) for e in ET.fromstring(f.read('xl/sharedStrings.xml'))]
        # FULL is rId2 in the pinned workbook. Read by column name, preserving blank cells.
        for _, row in ET.iterparse(f.open('xl/worksheets/sheet2.xml')):
            if not row.tag.endswith('}row'):
                continue
            line = int(row.get('r'))
            fields = {}
            for c in row:
                value = c.findtext('{*}v')
                if value:
                    fields[c.get('r').rstrip('0123456789')] = (strings[int(value)]
                                                             if c.get('t') == 's' else value)
            row.clear()
            if line == 1:
                headings = fields
                assert headings['B'] == 'REC' and headings['M'] == 'NumClicks'
                continue
            v = {headings[k]: t for k, t in fields.items()}
            key = tuple(v.get(h) for h in ('Year', 'Month', 'Day'))
            if key in dates:
                n = int(v['NumClicks'])
                selected[dates[key]].append((line, v.get('REC'),
                                             [v.get('ICI'+str(j)) for j in range(1, n)]))
    assert line == 18064
    return selected


def match(queries, path):
    days = {(str(d.year), str(d.month), str(d.day)): d for d, g in queries.values()}
    pool = full(path, days)
    for day in sorted(days.values()):
        print('S28V', day, len(pool[day]), 'records', len({r for _, r, _ in pool[day] if r}))
    for tolerance in (150, 1000):
        labels = {}
        counts = Counter()
        for k, (date, gaps) in sorted(queries.items()):
            feasible = [(i, rec, g) for i, rec, g in pool[date]
                        if len(g) == len(gaps) and all(g)]
            hits = [(i, rec) for i, rec, g in feasible
                    if all(abs(Decimal(v)*SEC-x) <= tolerance*10 for v, x in zip(g, gaps))]
            alt = [(i, rec) for i, rec, g in feasible
                   if max(abs(float(v)-x/SEC) for v, x in zip(g, gaps)) <= tolerance/1e6+1e-13]
            assert hits == alt
            unique = {r for _, r in hits if r}
            if len(unique) == 1 and all(r for _, r in hits):
                labels[k], = unique
            if k not in DISPUTED.values():
                counts[min(2, len(hits))] += 1
            print('lookup', tolerance, k, hits)
        older = [labels[i+824] for i in FILES if i+824 in labels]
        pairs = list(combinations(older, 2))
        print('rows 0/1/2+', dict(counts), 'REC', dict(Counter(older)),
              'same / all', sum(a == b for a, b in pairs), len(pairs))
        for i, j in LINKS:
            print('link', i, j, labels.get(i+824), labels.get(j+824),
                  'March label', labels.get(DISPUTED.get(j), '-'))


def main(table, wav, workbook):
    wham.check(wav)
    audio(wav)
    match(catalogue(table, wav), workbook)


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
