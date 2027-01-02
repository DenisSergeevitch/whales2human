"""Stratify frozen close queries using the reference A start in either direction."""
from collections import defaultdict
from decimal import Decimal
from itertools import product
from pathlib import Path
import runpy
import sys

near = runpy.run_path(sys.argv[2] if len(sys.argv) > 2 else str(Path(__file__).with_name('near.py')))
rows, refs = near['catalog'](Path(sys.argv[1]))
end = {'sw119': '4825.090', 'sw090': '21669.158', 'sw091': '15374.616'}
counts = defaultdict(list)
for day, stop in end.items():
    low, high = Decimal(near['clock'][day][0]), Decimal(stop)
    tags = [[i for i, row in rows.items() if row.tag == day+s] for s in 'ab']
    offers = defaultdict(set)
    for a, b in product(*tags):
        if near['timing'](rows[a], rows[b]):
            offers[a].add(b)
            offers[b].add(a)
    for a, b in refs:
        if a not in tags[0]:
            continue
        span = 'inside' if low <= near['elapsed'](rows[a]) <= high else 'outside'
        for side, q, ref in [('A', a, b), ('B', b, a)]:
            rivals = offers[q] - {ref}
            if not rivals:
                continue
            rival, = rivals
            n = len(rows[rival].gaps) + 1
            keep = {j for j in offers[q] if near['rhythm'](rows[q], rows[j])}
            for key in [(day, side, span, n), ('all', side, span, 0), ('all', side, 'both', n)]:
                counts[key].append((keep == {ref}, len(keep - {ref}) == 1))

print('day side span rival_clicks n correct hidden_issued')
for (day, side, span, n), cases in sorted(counts.items()):
    print(day, side, span, n or 'all', len(cases), *map(sum, zip(*cases)))
