"""Pool complete fixed-seed batches. Print percentages and Monte Carlo SE in pp."""
from pathlib import Path
import numpy as np
import sys

def rate(k,n):
    p=k/n
    return '%d/%d %.6f (%.6f)'%(k,n,100*p,100*np.sqrt(p*(1-p)/n))

batches=int(sys.argv[1])
a=np.vstack([np.loadtxt(Path('batches')/('%04d'%i)) for i in range(batches)])
assert np.array_equal(a[:,:2],np.array([(i,k) for i in range(batches) for k in range(13)]))
assert np.all(a[:,2]==2000)
for k in range(13):
    rows=a[a[:,1]==k]
    n,passed,full,omit,major=rows[:,2:7].sum(0).astype(int)
    assert passed<=major<=full and passed<=full-omit
    print(k,rate(passed,n),'full',full,'fail deletion after full',omit,'majority after full',major,
          'gains',*['%+.6f'%x for x in rows[:,7:].mean(0)])
d=np.loadtxt('diagnostic.dat')
assert np.array_equal(d[:,:2],np.array([(i,k) for i in range(250) for k in range(3)]))
assert np.all(d[:,2:].sum(1)==2000)
for k in range(3):
    a,b,c,e=d[d[:,1]==k,2:].sum(0).astype(int)
    n=a+b+c+e
    print(k,'neither,consecutive only,original only,both',a,b,c,e)
    print('original',rate(c+e,n),'consecutive',rate(b+e,n))
