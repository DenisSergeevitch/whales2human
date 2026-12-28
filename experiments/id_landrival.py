"""Reconstruct early timing links for every rival of each first eligible query."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import csv
import json
import runpy
import sys

import numpy as np

HERE = Path(__file__).resolve().parent


def select(rows):
    chosen = {}
    for r in sorted(rows, key=lambda x:(x['t'],x['i'])):
        assert datetime.fromtimestamp(r['t'],timezone.utc).date().isoformat() == r['day']
        if r['day'] < '2019-11-05' and len(r['ys']) >= 2:
            chosen.setdefault((r['a'],r['b']), r)
    return list(chosen.values())


def screen(row, left, right, link):
    i, j = row['i'], row['j']
    assert len(right) == len(row['ys'])
    np.testing.assert_allclose(left[i][0], row['x'], rtol=0, atol=1e-8)
    np.testing.assert_allclose([v for v,_ in right], row['ys'], rtol=0, atol=1e-8)
    graph = {(a,b) for a,(_,x) in enumerate(left) for b,(_,y) in enumerate(right)
             if link(x,y) is not None}
    degree_a = Counter(a for a,b in graph)
    degree_b = Counter(b for a,b in graph)
    reciprocal = {b:a for a,b in graph if degree_a[a]==degree_b[b]==1}
    assert reciprocal.get(j) == i
    main = right[j][1]
    result = Counter(queries=1)
    for k,(_,times) in enumerate(right):
        if k == j:
            continue
        same = link(main,times) is not None
        reverse = link(times,main) is not None
        other = k in reciprocal and reciprocal[k]!=i
        result['rivals'] += 1
        result['same'] += same
        result['reverse'] += reverse
        result['disagree'] += same != reverse
        result['other'] += other
        result['both'] += same and other
        result['same_only'] += same and not other
        result['other_only'] += other and not same
        result['neither'] += not (same or other)
    assert result['rivals'] == sum(result[k] for k in ('both','same_only','other_only','neither'))
    for k in ('same','other','both','neither'):
        result['any_'+k] = int(result[k]>0)
    return result


def audit(root):
    path = HERE/'id_bandnull_approach.py'
    assert sha256(path.read_bytes()).hexdigest() == '77d446ce5287364fba6fda64de843e752c6438001fb386e19b82fcf59eeb111d'
    # The helper reads argv[1] and checks the four upstream digests on import.
    assert Path(sys.argv[1]) == root
    h = runpy.run_path(str(path))
    windows = {(a,b,t):(x,y) for t,a,x,b,y in h['windows']()}
    rows = json.loads((root/'roster.json').read_text())
    dates = defaultdict(Counter)
    for row in select(rows):
        x,y = windows[row['a'],row['b'],row['t']]
        left = h['groups'](*h['early'](h['A'],row['a'],x))
        right = h['groups'](*h['early'](h['B'],row['b'],y))
        dates[row['day']].update(screen(row,left,right,h['link']))
    return dates


if __name__ == '__main__':
    dates = audit(Path(sys.argv[1]))
    total = sum(dates.values(),Counter())
    fields = ('queries rivals same reverse disagree other both same_only other_only neither '
              'any_same any_other any_both any_neither').split()
    with (HERE/'id-landrival.csv').open('w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['sample', *fields])
        for name, counts in [('all',total),*sorted(dates.items()),
                             *(('omit-'+d,total-c) for d,c in sorted(dates.items()))]:
            writer.writerow([name,*(counts[k] for k in fields)])
