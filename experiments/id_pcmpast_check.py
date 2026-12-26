"""Recount coverage, matched earlier date shifts and concentration."""
import csv
from pathlib import Path
from statistics import mean,median

here = Path(__file__).resolve().parent
def read(name):
    with (here/f'id-pcmpast-{name}.csv').open() as f:
        return list(csv.DictReader(f))

offsets = read('offsets')
for oracle in ('0','1'):
    pools = []
    for mode in ('held','included'):
        # The same reference and calibration fold can recur across query dates.
        values = {}
        for r in offsets:
            if r['oracle']==oracle and r['pool']==mode:
                key = (r['a'],r['clip'])
                val = float(r['offset'])
                assert key not in values or values[key]==val
                values[key] = val
        pools.append(values)
    a,b = pools
    assert a.keys()==b.keys()
    delta = [b[k]-a[k] for k in a]
    print('included minus held',oracle,len(delta),mean(delta),median(map(abs,delta)),max(map(abs,delta)))
    if oracle=='1':
        assert all(int(r['same'])==0 for r in offsets if r['oracle']==oracle)
rows = [r for r in read('decisions') if r['pool']=='between' and r['oracle']=='0']
assert len(rows)==len({(r['a'],r['clip']) for r in rows})==236
for field,v in [('all',''),('a','2005-02-01'),('actual','5560')]:
    for selective in ('0','1'):
        g = [r for r in rows if r.get(field)!=v and r['accepted']>=selective]
        print('exclude',field if v else 'none',v,selective,len(g),
              sum(r['actual']==r['raw_name'] for r in g),
              sum(r['actual']==r['adjusted_name'] for r in g),sum(int(r['missing']) for r in g))
