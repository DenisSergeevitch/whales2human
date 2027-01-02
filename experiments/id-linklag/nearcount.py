"""Reparse all offers and query two undirected graphs on #3651 references."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
from contextlib import redirect_stdout
import csv
from decimal import Decimal as D, InvalidOperation
from itertools import accumulate, combinations, product
from pathlib import Path
import runpy
import sys

LINES = {'sw119': '4692.779 1870.173133 -1.181',
         'sw090': '5987.938 1449.802221 -5.789',
         'sw091': '8222.427 2011.473146 -6.208'}


def parse(path):
    offers = defaultdict(dict)
    with path.open(encoding='utf-8-sig', newline='') as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            tag = row['REC'].strip()[:6]
            if tag[:-1] not in LINES or tag[-1] not in 'ab':
                continue
            try:
                n = int(row['nClicks'])
                if n not in (4, 5, 6):
                    continue
                start = D(row['TsTo'])
                gaps = [D(row[f'ICI{k}']) for k in range(1, n)]
            except (InvalidOperation, ValueError, TypeError):
                continue
            if not start.is_finite() or any(not g.is_finite() or g <= 0 for g in gaps):
                continue
            if tag == 'sw119b' and start <= D('1023.2') and start+sum(gaps) >= D('1019.2'):
                continue
            if tag == 'sw091a':
                if start <= 6432 <= start+sum(gaps):
                    continue
                if start > 6432:
                    start += D('11.23')
            offers[tag][i] = start, tuple(accumulate(gaps, initial=D(0)))
    return offers


def compatible(x, y):
    for a, b in product(combinations(x, 4), combinations(y, 4)):
        diffs = [s-t for s, t in zip(a, b)]
        if max(diffs)-min(diffs) <= D('.001'):
            return True
    return False


def graphs(day, offers):
    t0, offset, ppm = map(D, LINES[day].split())
    right = sorted((t, i, marks) for i, (t, marks) in offers[day+'b'].items())
    times = [r[0] for r in right]
    timing, four = defaultdict(set), defaultdict(set)
    for i, (t, x) in offers[day+'a'].items():
        center = t-offset-ppm*(t-t0)/1000000
        lo = bisect_left(times, center-D('.1'))
        hi = bisect_right(times, center+D('.1'))
        for _, j, y in right[lo:hi]:
            timing[i].add(j)
            timing[j].add(i)
            if compatible(x, y):
                four[i].add(j)
                four[j].add(i)
    return timing, four


def score(pairs, graph):
    counts = [0]*4
    for q, ref in pairs:
        options = graph[q]
        counts[0] += options == {ref}
        counts[1] += len(options) == 1 and ref not in options
        counts[2] += len(options) != 1
        counts[3] += len(options - {ref}) == 1
    return counts


path = Path(sys.argv[1])
panel = runpy.run_path(str(Path(__file__).resolve().parents[1]/'coda-sequence-links/panel.py'))
with redirect_stdout(None):
    rows, refs, _, _ = panel['rebuild'](path)
offers = parse(path)
print('day side subset n inside rivals multi time_ok other hold hidden four_ok other hold hidden')
for day in LINES:
    timing, four = graphs(day, offers)
    links = [(i, j) for i, j in refs if rows[i].tag == day+'a']
    assert all(i in offers[day+'a'] and j in offers[day+'b'] for i, j in links)
    for side in 'AB':
        pairs = links if side == 'A' else [(j, i) for i, j in links]
        close = [(i, j) for i, j in pairs if timing[i] - {j}]
        for name, subset in [('all', pairs), ('close', close)]:
            print(day, side, name, len(subset), sum(j in timing[i] for i, j in subset),
                  len(close), sum(len(timing[i] - {j}) > 1 for i, j in subset),
                  *score(subset, timing), *score(subset, four))
