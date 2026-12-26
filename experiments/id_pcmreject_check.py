"""Recount strict ranks against exported calibration scores."""
from collections import defaultdict, Counter
from pathlib import Path
import csv

here = Path(__file__).resolve().parent
def read(name):
    with (here/f'id-pcmreject-{name}.csv').open() as f:
        return list(csv.DictReader(f))

def key(r):
    return r['panel'],r['test'],r['a'],r['b']

cal = defaultdict(list)
for r in read('calibration'):
    assert r['a']<r['date']<r['b']
    cal[key(r)].append(r)
counts = Counter()
for r in read('decisions'):
    pool = cal[key(r)]
    assert r['component'] not in {t['component'] for t in pool}
    rank = 1+sum(float(t['score'])>=float(r['test_score']) for t in pool)
    assert rank==int(r['rank'])
    assert int(r['veto'])==(rank==1 and r['base']=='1')
    counts[key(r)[:2]+(r['base'],rank==1)] += 1
for k,n in sorted(counts.items()):
    print(*k,n)
for k,rows in sorted(cal.items()):
    if k[:2]==('all','raw'):
        best = max(rows,key=lambda t:float(t['score']))
        print(k[2],k[3],best['date'],best['clip'],best['missing'])
