"""Summarize attainable counts without combining incompatible outcomes."""
import csv
from math import comb
from pathlib import Path
from itertools import product

here = Path(__file__).resolve().parent
with (here/'id-bandnull-oneview.csv').open() as f:
    rows = [{k:(v if k in ('mode','method') else int(v)) for k,v in r.items()}
            for r in csv.DictReader(f)]

out = []
for n in (8,10):
    for mode,method in product(('frozen','refit'),('local','global')):
        block = [r for r in rows if (r['pairs'],r['mode'],r['method'])==(n,mode,method)]
        for drop in [*range(n+1),'any']:
            subset = [r for r in block if drop=='any' or r['neither']==drop]
            total = sum(r['choices'] for r in subset)
            expected = 3**n if drop=='any' else comb(n,drop)*2**(n-drop)
            assert total==expected
            better = sum(r['choices'] for r in subset if r['right']>r['wrong'])
            worse = sum(r['choices'] for r in subset if r['right']<r['wrong'])
            vals = dict(pairs=n,mode=mode,method=method,neither=drop,
                        histories=total,more_right=better,tied=total-better-worse,more_wrong=worse)
            for name in ('right','wrong','hold','missing','margin'):
                v = [r['right']-r['wrong'] if name=='margin' else r[name] for r in subset]
                vals[name+'_min'],vals[name+'_max'] = min(v),max(v)
            out.append(vals)
with (here/'id-bandnull-oneview-summary.csv').open('w',newline='') as f:
    w = csv.DictWriter(f,fieldnames=out[0],lineterminator='\n')
    w.writeheader()
    w.writerows(out)
