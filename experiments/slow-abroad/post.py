"""Exposed sensitivity checks. Do not change the primary decision."""
import importlib.util
from pathlib import Path
import sys
from statistics import fmean

import numpy as np

spec = importlib.util.spec_from_file_location('study',Path(__file__).with_name('analysis.py'))
study = importlib.util.module_from_spec(spec)
spec.loader.exec_module(study)


def average(x,group):
    return fmean(fmean(x[group==k]) for k in sorted(set(group)))


def balance(rows):
    keys = sorted({r.block for r in rows})
    ix = np.array([keys.index(t.block) for t in rows])
    y = np.array([t.hit for t in rows],dtype=int)
    z = study.by_block(rows, ix, len(keys), True)
    total = np.isfinite(z).sum(axis=2)
    use = total[:,:2].min(axis=1)>=2
    if not use.any():
        print('No coverage.')
        return
    z,n,y,ix = (v[use] for v in (z,total,y,ix))
    # Draw m of each donor set's n blocks without replacement. The extra
    # expected squared loss is the sampling variance of the subset mean.
    m = n.min(axis=1)[:,None]
    variance = np.nanvar(z,axis=2,ddof=1)*(1/m-1/n)
    fit = np.nanmean(z,axis=2)
    loss = (fit-y[:,None])**2
    print('Covered rows, hits, blocks, always-zero loss',len(y),sum(y),len(set(ix)),f'{average(y,ix):.8f}')
    for i,name in enumerate(('Clan','Place','Any')):
        print(name,'median blocks per row, loss, expected equal-block loss',
              np.median(n[:,i]),f'{average(loss[:,i],ix):.8f}',
              f'{average(loss[:,i]+variance[:,i],ix):.8f}')


if __name__=='__main__':
    data = study.pacific(sys.argv[1])
    clean = [x for x in data if not x.coarse]
    print('Primary roster')
    balance(clean)
    print('Without GAL in targets AND donors')
    balance([x for x in clean if x.loc!='GAL'])
    print('Restoring coarse')
    balance(data)
