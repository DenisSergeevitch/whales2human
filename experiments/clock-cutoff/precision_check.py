"""Reproduce the first range-scalar discrepancy on artificial draw 351603."""
from argparse import ArgumentParser
from copy import deepcopy
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from published import parent_positions
from run import reader, caps, fitted, paired_rows, thin

SEED=351603


def trace(h,x,y):
    if [r[:4] for r in x]!=[r[:4] for r in y]:
        raise ValueError('The rows or their order changed')
    def total(rows):
        e,sd,p,n,usual=h.total(rows,np.random.default_rng(SEED+1000000),4000)
        return np.array([e,e+usual,usual])
    def usable(rows):
        return np.isfinite(np.stack([r[5] for r in rows]))
    i,j=np.where(usable(x)!=usable(y))
    print('identical ordered row keys',len(x),'changed eligibility cells',len(i))
    hybrid=list(x)
    for a,b in zip(i,j):
        row=list(hybrid[a])
        for k in (5,6):
            row[k]=row[k].copy()
            row[k][b]=y[a][k][b]
        hybrid[a]=tuple(row)
        print('changed row (zero-based)',a,'slide s',h.SLIDES[b])
    print('excess, unshifted score, mean of shifted scores')
    for name,rows in [('original',x),('one-cell check',hybrid),('parent',y)]:
        print(name,*(f'{v:.9f}' for v in total(rows)))


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('tables',type=Path)
    loader=reader()
    h,raw=loader.inputs(p.parse_args().tables)
    sample=[(station,rec,{np.int64(k):a for k,a in w.items()}) for station,rec,w in raw]
    rho=h.hang(sample)
    clocks={a:fitted(a,'kept') for _,_,w in sample for a in w.values()}
    rng=np.random.default_rng(SEED)
    donors=h.strangers(sample,rng)
    def draw():
        return paired_rows(h,sample,rho,donors,deepcopy(rng),'all',clocks,1.4)
    original=draw()
    parent_positions(h,raw,loader)
    corrected=draw()
    trace(h,original,corrected)
    trace(h,*(thin(sample,rows,SEED,caps()['all']) for rows in (original,corrected)))
