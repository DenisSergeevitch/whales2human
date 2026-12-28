"""Enumerate the added consecutive seven paths without any eight-click union."""
import csv
from itertools import product
from pathlib import Path
import runpy
import sys
import numpy as np
from scipy.spatial import cKDTree


def directed(x,y):
    grid = np.lib.stride_tricks.sliding_window_view(x,7)
    gap = np.diff(grid,axis=1)
    starts = np.flatnonzero((gap.min(1)>=.1)&(gap.max(1)<=2)&(gap.std(1)>.025))
    u = grid[starts,1:]-grid[starts,:1]
    tree = cKDTree(u[:,:3])
    origins = set()
    for steps in product((1,2,3),repeat=3):
        prefix = np.cumsum([0,*steps])
        j = np.arange(len(y)-prefix[-1])
        v = y[j[:,None]+prefix[1:]]-y[j,None]
        # u[2] <= 6 s, so each feasible elapsed pair differs by <= 8 ms.
        matches = tree.query_ball_point(v,.008000001,p=np.inf)
        counts = np.fromiter(map(len,matches),int)
        if not counts.sum():
            continue
        a = np.fromiter((k for ids in matches for k in ids),int)
        b = np.repeat(j,counts)
        delta = v[b]-u[a,:3]
        lo = np.maximum(-.001,((delta-.002)/u[a,:3]).max(1))
        hi = np.minimum(.001,((delta+.002)/u[a,:3]).min(1))
        ok = lo<=hi
        a,b,lo,hi = a[ok],b[ok],lo[ok],hi[ok]
        last = b+prefix[-1]
        for k in (3,4,5):
            idx = last[:,None]+[1,2,3]
            row,col = np.nonzero(idx<len(y))
            nxt = idx[row,col]
            t = u[a[row],k]
            err = y[nxt]-y[b[row]]-t
            lower = np.maximum(lo[row],(err-.002)/t)
            upper = np.minimum(hi[row],(err+.002)/t)
            ok = lower<=upper
            a,b,last,lo,hi = a[row[ok]],b[row[ok]],nxt[ok],lower[ok],upper[ok]
        origins.update(zip(starts[a].tolist(),b.tolist()))
    return origins


def peak(origins,x,y):
    data = [(x[i]-y[j],int(x[i]//60)) for i,j in origins]
    scores = []
    for edge in sorted({s for s,_ in data}):
        keep = []
        for m in sorted({m for s,m in data if 0<=s-edge<=2}):
            if not keep or m>=keep[-1]+2:
                keep.append(m)
        scores.append((len(keep),edge))
    strong = [edge for n,edge in scores if n>=3]
    best,lag = max(scores,key=lambda z:z[0],default=(0,None))
    return best,lag,bool(strong and strong[-1]-strong[0]>2)


def arms(old,api,i,x,y):
    yield 'blank',y,None
    one = api.plant(old,x,y,364100+i,minimum=3)
    if one is None:
        for name in ('two','first','last','interior','random','rival'):
            yield name,None,None
        return
    offset,_,mix,starts,copies = one
    yield 'two',np.union1d(y,copies[:2]),None
    source = x[np.array(starts)[:,None]+np.arange(8)]
    tilted = copies+.0005*(source-source[:,:1])
    for name,k in [('first',0),('last',7),('interior',3)]:
        yield name,np.union1d(y,np.delete(tilted,[k,8+k])),offset
    omitted = np.random.default_rng(364300+i).integers(0,8,4)
    yield 'random',np.union1d(y,np.delete(tilted,8*np.arange(4)+omitted)),offset
    two = api.plant(old,x,y,364200+i,minimum=3)
    rival = np.union1d(mix,two[2]) if two is not None and abs(two[0]-offset)>4 else None
    yield 'rival',rival,None


def audit(root):
    helper = runpy.run_path(str(Path(__file__).with_name('id_clocktransfer.py')))
    old,api,pairs = helper['load'](root)
    i = min((k for k in range(len(pairs)) if k not in (27,37)),
            key=lambda k:(len(pairs[k][0])+len(pairs[k][1]),k))
    x,y,*_ = pairs[i]
    for name,z,offset in arms(old,api,i,x,y):
        if z is None:
            yield [i,name,0,'','','','','','','',0,0]
            continue
        f = directed(x,z)
        r = {(j,k) for k,j in directed(z,x)}
        n,lag,veto = peak(f|r,x,z)
        assert (n,lag)==api.peak(f|r,x,z)
        accepted = n>=3 and not veto
        wrong = accepted and offset is not None and abs(lag-offset)>2
        yield [i,name,1,len(f),len(r),len(f|r),n,int(n>=3),int(veto),int(accepted),
               int(accepted and not wrong),int(wrong)]


if __name__ == '__main__':
    rows = list(audit(Path(sys.argv[1])))
    with Path(__file__).with_name('id-clocksevencheck.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('pair condition available forward reverse origins minutes raw veto accepted hit wrong'.split())
        out.writerows(rows)
