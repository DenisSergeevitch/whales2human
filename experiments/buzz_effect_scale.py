"""Post-review descriptive effect scale; input is buzz_time_direction.py --events output."""
import collections, csv, sys
import numpy as np
rows=list(csv.DictReader(open(sys.argv[1], newline='')))
assert len(rows)==1738
res=np.array([float(r['y'])-float(r['pred_own']) for r in rows])
past=np.array([int(r['past']) for r in rows]); pairs=np.array([r['pair'] for r in rows])
print('prevalence',past.mean(),'pooled residual difference',res[past==1].mean()-res[past==0].mean())
for pair in sorted(set(pairs)):
    print(pair,res[(pairs==pair)&(past==1)].mean()-res[(pairs==pair)&(past==0)].mean())
print('idealized 5% shift',np.sqrt((1-.95**2)*37.20422149223923**2/(past.mean()*(1-past.mean()))))
for origin in (0,300):
    groups=collections.defaultdict(lambda: collections.defaultdict(lambda: np.zeros(4)))
    for r,e,c in zip(rows,res,past):
        a=groups[r['recipient']][int((float(r['t'])+origin)//600)]; a[c]+=e; a[2+c]+=1
    rng=np.random.default_rng(20261222); totals=np.zeros((10000,4))
    for tag,blocks in groups.items():
        a=np.array(list(blocks.values())); totals+=a[rng.integers(len(a),size=(10000,len(a)))].sum(1)
    q=totals[:,1]/totals[:,3]-totals[:,0]/totals[:,2]
    print('origin',origin,'blocks',sum(map(len,groups.values())),'percentiles',np.quantile(q,[.025,.975]))
