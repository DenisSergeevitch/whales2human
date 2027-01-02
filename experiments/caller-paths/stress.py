"""Degrade artificial copies with known paths, using 48 S04 templates."""
from pathlib import Path
from collections import Counter
import csv
import numpy as np
import sys
from replay import shapes
from cases import CONFIG,draw
from attribute import review


def observations(i,a,b):
    # Independent distances in samples rounded at 40 samples per metre.
    # A near 96 / 91, far 490 / 489. B far 490 / 490, near 96 / 101.
    rng=np.random.default_rng(5657+i)
    rng.standard_normal(122)
    x=rng.normal(0,.015,(18000,4))
    for k,(u,v) in enumerate(zip((96,91,490,489),(490,490,96,101))):
        x[9900+u-30:9900+u+31,k]+=a
        x[14700+v-30:14700+v+31,k]+=b
    return x[:,:2],x[:,2:],[15190,14796]


def run(root,output):
    bank=dict(shapes(root))
    stats={}
    with output.open('x') as out:
        w=csv.writer(out,lineterminator='\n')
        w.writerow(['draw','kind','gain','before','after','reason','previous'])
        for i,h in bank.items():
            first=draw('inverted_B',i,h)
            other=observations(i,h,-h)
            assert all(np.array_equal(a,b) for a,b in zip(first,other))
            for kind,b in [('exact',-h),('smooth',-np.convolve(h,[.25,.5,.25],'same')),
                           ('smear',-h-.8*np.r_[np.zeros(4),h[:-4]]),
                           ('distinct',bank[12*(i//12)+(i+1)%12])]:
                if kind in ('smooth','smear'):
                    b=b*(.4/max(abs(b)))
                for gain in (1,.30,.10,.03):
                    r=review(*observations(i,h*gain,b),CONFIG)
                    assert r.get('site') in (None,'B') and r.get('caller') is None
                    stats.setdefault((kind,gain),Counter())[r.get('site') or r['reason']]+=1
                    w.writerow([i,kind,gain,r.get('geometry_only'),r.get('site'),
                                r['reason'],round(max(v for t,v in r['previous']),5)])
    print('kind gain B_site possible_copy weak_match other')
    for (kind,gain),count in stats.items():
        n=[count[k] for k in ['B','possible_copy','weak_match']]
        print(kind,gain,*n,sum(count.values())-sum(n))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    run(Path(sys.argv[1]),Path(sys.argv[2]))
