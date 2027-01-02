"""Timing reconstruction adapted from #3302, then separate per-view IPI medians."""
from collections import Counter
import csv
from decimal import Decimal as D, ROUND_HALF_UP
from hashlib import sha256
from itertools import product
from dataclasses import dataclass
from pathlib import Path
from statistics import median

TAGS = ('sw090a', 'sw090b')
FIRST = ((2092, 2377), (2173, 2460))


def table(path, digest):
    assert sha256(path.read_bytes()).hexdigest() == digest
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def marks(r):
    t = D(r['TsTo'])
    for k in range(1, int(r['nClicks']) + 1):
        if k > 1:
            d = D(r.get(f'ICI{k-1}') or 0)
            if not d.is_finite() or d <= 0:
                break
            t += d
        x = D(r.get(f'IPI{k}') or 0)
        valid = x.is_finite() and x > D('2.72') and x != 65535
        yield t, int((x*120).to_integral_value(rounding=ROUND_HALF_UP)) if valid else None


def prepare(directory, radius=1):
    root = Path(directory)
    t = table(root/'S19A/dswp-2014-2016-retagged-maor-2025.csv',
              '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    p = table(root/'pairs.csv',
              '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
    rows = {i: r for i, r in enumerate(t, 2) if r['Tag'] in TAGS}
    ticks = {i: list(marks(r)) for i, r in rows.items()}
    links = []
    for r in p:
        if r['table'] == 'S19A' and {r['tag'], r['other_tag']} == set(TAGS):
            pair = int(r['line']), int(r['other_line'])
            links.append(pair if r['tag'] == TAGS[0] else pair[::-1])
    freq = Counter(i for pair in links for i in pair)
    bad = set()
    for tag in TAGS:
        all_marks = sorted((t, i) for i, m in ticks.items() if rows[i]['Tag'] == tag
                           for t, _ in m)
        for k, (t, i) in enumerate(all_marks):
            j = k+1
            while j < len(all_marks) and (all_marks[j][0]-t)*1000 <= radius:
                if i != all_marks[j][1]:
                    bad.update([(t, i), all_marks[j]])
                j += 1

    def align(a, b):
        aa, bb = ticks[a], ticks[b]
        matches = [(x, y) for x, y in product(aa, bb)
                   if abs((x[0]-aa[0][0])-(y[0]-bb[0][0])) <= D('.001')]
        left, right = map(Counter, zip(*matches))
        return [(x, y) for x, y in matches if left[x] == right[y] == 1
                and (x[0], a) not in bad and (y[0], b) not in bad]

    def block(i):
        return tuple(rows[i][k] for k in ('Tag', 'REC', 'Bout'))

    for a0, b0 in FIRST:
        pairs = {a: b for a, b in sorted(links, key=lambda p: (ticks[p[0]][0][0], p[0]))
                 if freq[a] == freq[b] == 1 and block(a) == block(a0) and block(b) == block(b0)}
        assert all(pairs[a0+k] == b0+k for k in range(4))
        yield a0, [Series(a, b, 4*r//len(pairs),
                          tuple(ticks[i][0][0] for i in (a, b)),
                          tuple(ticks[i][-1][0] for i in (a, b)), align(a, b))
                   for r, (a, b) in enumerate(pairs.items())]


@dataclass
class Series:
    a: int
    b: int
    q: int
    start: tuple
    end: tuple
    clicks: list

    def values(self, parity=None):
        ans = []
        for tag in range(2):
            marks = [pair[tag][1] for j, pair in enumerate(self.clicks)
                     if parity is None or j % 2 == (parity ^ tag)]
            kept = [v for v in marks if v is not None]
            if len(kept) < (3 if parity is None else 2):
                return None
            ans.append(median(kept))
        return tuple(ans)
