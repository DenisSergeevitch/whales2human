"""Score reciprocal winners. Accept a CSV on stdin."""
from collections import defaultdict
import csv
import sys

rows = list(csv.DictReader(sys.stdin))
assert len(rows) == 19*18*2
for exclude, remove in [('', False), ('', True), ('243a', False), ('243a', True)]:
    cells = defaultdict(list)
    for r in rows:
        a, b = r['query'], r['target']
        if exclude in (a, b) or (remove and {a, b} == {'248a', '248b'}):
            continue
        cells[a, r['half']].append(r)
    passed = set()
    for (a, h), options in sorted(cells.items()):
        r, second = sorted(options, key=lambda x: -int(x['hits']))[:2]
        n, b = int(r['hits']), r['target']
        if n > int(second['hits']) and n >= 10*max(1, int(r['reverse'])):
            passed.add((a, b, h))
        if not remove and a.startswith('248'):
            mate = next(x for x in options if x['target'].startswith('248'))
            print(a, h, 'top example', b, n, 'pace better/tied incl mate',
                  sum(int(x['pace']) > int(mate['pace']) for x in options),
                  sum(x['pace'] == mate['pace'] for x in options))
    winners = sorted((a, b) for a, b, h in passed if a < b and h == '1'
                     and all((i, j, k) in passed for i, j in [(a, b), (b, a)] for k in '12'))
    print('exclude', exclude or '-', 'remove edge', remove, winners)
