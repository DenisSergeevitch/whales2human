"""After scoring, check only the inserted starts by direct subset enumeration."""
from itertools import combinations
from pathlib import Path
import runpy
import csv
import sys
import numpy as np

here = Path(__file__).parent
loss = runpy.run_path(str(here/'id_clockloss.py'))
old,api,stamps = loss['load'](Path(sys.argv[1]))
with (here/'id-clockcap.csv').open() as f:
    rows = {(int(r['seed_base']),int(r['pair']),r['condition']): r
            for r in csv.DictReader(f) if r['method']=='cap'}
for seed in (363900,363928):
    for name in ('original','joint'):
        verified,extra = [],[]
        for i,x,y in loss['pairs'](old,stamps):
            lag,_,_,starts,copies = api.plant(old,x,y,seed+i)
            source = x[np.array(starts)[:,None]+np.arange(8)]
            keep = np.ones_like(copies,dtype=bool)
            if name=='joint':
                copies += .0005*(source-source[:,:1])
                keep[:2,3] = False
            mix = np.union1d(y,copies[keep])
            n = 0
            for src,dst,ok in zip(source,copies,keep):
                def passes():
                    for choose in combinations(np.flatnonzero(ok)[1:],6):
                        indices = np.array((0,*choose))
                        v = dst[indices[1:]]-dst[0]
                        step = np.diff(mix.searchsorted(dst[indices]))
                        for omit in range(1,7):
                            selected = np.delete(np.arange(8),omit)
                            if np.any(step>3*np.diff(selected)):
                                continue
                            u = src[selected[1:]]-src[0]
                            if max(-.001,max((v-u-.002)/u))<=min(.001,min((v-u+.002)/u)):
                                return True
                    return False
                n += int(passes())
            r = rows[seed,i,name]
            assert n<=int(r['origins'])
            verified.append(n)
            if (n>=3)!=bool(int(r['hit'])):
                extra.append(i)
        print(seed,name,'starts',sum(verified),'at least three',sum(n>=3 for n in verified),
              'disagreement pairs',extra)
