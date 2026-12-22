"""Separate positional extraction. Integrate using rational midpoints."""
from collections import Counter
import csv
from datetime import date
from decimal import Decimal
from fractions import Fraction
from itertools import combinations, pairwise, product
from math import floor
from pathlib import Path
import sys

import xlrd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import click_rounding as main


def rows(key, args):
    if key == 'S04':
        # Recreate the W01 list rather than reading it from the manifest.
        files = {'sw140a': [2, 3, 15, 16], 'sw140b': [7, 8, 11, 12, 13, 14, 25, 27,
                 28, 30, 31, 33, 36, 38], 'sw143a': range(1, 10)}
        seen = []
        for tag, parts in files.items():
            d = '2018-05-23' if tag.startswith('sw143') else '2018-05-20'
            for part in sorted(parts, key=str):
                base = f'{tag}_Coda_{part}'
                sheet = xlrd.open_workbook(str(args.may / (base + '.xls'))).sheets()[0]
                for i in range(1, sheet.nrows):
                    marks = {j: Decimal(repr(sheet.cell_value(i, j))) for j in range(4, sheet.ncols)
                             if sheet.cell_value(i, j) != ''}
                    if len(marks) < 5 or max(marks) != len(marks) + 3:
                        continue
                    g = [b - a for a, b in pairwise(marks.values())]
                    if min(g[:7]) < Decimal('.001'):
                        continue
                    if any(d == day and tag != t and len(g) == len(v)
                           and max(abs(a-b) for a, b in zip(g, v)) < Decimal('.002')
                           for day, t, v in seen):
                        continue
                    seen.append((d, tag, g))
                    yield d, f'{base}/{i+1}', g[:7]
        return
    path = args.galapagos if key == 'S03' else args.mediterranean
    with path.open(newline='', encoding='utf-8-sig') as f:
        records = csv.reader(f)
        next(records)
        for i, row in enumerate(records, 2):
            if key == 'S03':
                d = date.fromisoformat(row[12])
                v = row[13:38]
                while v and not v[-1].strip():
                    v.pop()
            else:
                d = date(*map(int, row[15:18]))
                v = row[6:6+int(row[4])-1]
            if len(v) >= 4 and all(t.strip() for t in v[:7]):
                g = list(map(Decimal, v[:7]))
                if min(g) >= Decimal('.001'):
                    yield d.isoformat(), str(i), g


def recount(g):
    def events(v):
        return (any(a == b for a, b in combinations(v[:3], 2)),
                any(a == b for a, b in product(v[:3], v[3:])))
    x = [Fraction(t) * 1000 for t in g]
    times = [sum(x[:i], Fraction()) for i in range(len(x)+1)]
    # Integrating floor(t + u) over a full period absorbs the half tick.
    # The fixed click-grid comparison uses u = 1/2.
    def at(u):
        return events([floor(b + u) - floor(a + u) for a, b in pairwise(times)])
    cuts = sorted({-v % 1 for v in times} | {Fraction(1)})
    lengths = [Fraction(), Fraction()]
    for a, b in pairwise(cuts):
        early, late = at((a + b) / 2)
        if early:
            lengths[0] += b - a
        if late:
            lengths[1] += b - a
    rounded = [int((v*1000).to_integral_value(rounding='ROUND_HALF_UP')) for v in g]
    return events(g), events(rounded), at(Fraction(1, 2)), tuple(lengths)


if __name__ == '__main__':
    args = main.arguments()
    for key, source in main.panels(args).items():
        _, panel = main.select(source)
        actual = {(d, i): main.evaluate(g) for d, records in panel.items() for i, g in records}
        new_rows = list(rows(key, args))
        sizes = Counter(d for d, _, _ in new_rows)
        expected = {(d, i): recount(g) for d, i, g in new_rows if sizes[d] > 1}
        assert actual == expected and actual
        late = [s[3][1] for s in expected.values() if s[1][1] and not s[0][1]]
        print('checked', key, len(actual), 'new', len(late), 'always', late.count(1),
              'mean retention', float(sum(late) / len(late)))
