"""Second event builder, exhaustive neighbor search and integer losses for T-1555.

Share pinned inputs, offsets, fold assembly, support checks and text output.
"""
from bisect import bisect_left,bisect_right
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.spatial.distance import cdist


S = 1_000_000_000


def veto(x,y,t):
    a,b = [v[bisect_right(v,t-20*S):bisect_right(v,t)] for v in (x,y)]
    needed = max(4,(min(len(a),len(b))+4)//5)
    delta = []
    for stamp in b:
        left,right = bisect_left(a,stamp-3*S),bisect_right(a,stamp+3*S)
        delta.extend(a[left:right]-stamp)
    delta.sort()
    return any(v-u<=4_000_000 for u,v in zip(delta,delta[needed-1:]))


def build(A,B,tag,day,shift):
    x,z = A
    y,w = B
    gaps = np.diff(y)
    rows = []

    def good(g):
        return all(200_000_000<=v<=1_500_000_000 for v in g)

    def source(t):
        end = bisect_right(x,t-S)
        if end<9 or not z[end-1]>=100 or x[end-1]+3*S<=t:
            return
        tail = [x[k]-x[k-1] for k in range(end-4,end)]
        if good(tail):
            return end-1,tail[1]<tail[2] and tail[2]<tail[3],sum(sorted(tail)[1:3])/(2*S)

    for j in range(24,len(y)-6,6):
        t = y[j]
        if not w[j]>=100 or any(t-k[0]<60*S or k[-1]-t<12*S for k in (x,y)):
            continue
        recent = list(gaps[j-10:j])
        if not good(recent):
            continue
        _,lo,mid,hi,_ = sorted(recent[:5])
        _,lo2,mid2,hi2,_ = sorted(recent[5:])
        if hi<lo2:
            lower,upper = hi,lo2
        elif hi2<lo:
            lower,upper = hi2,lo
        else:
            continue
        current = source(t)
        if not current or veto(x,y,t):
            continue
        i,flag,pace = current
        decoy = source(t-30*S)
        stale = int(bool(decoy and decoy[1]))
        if not np.isfinite([w[j-5],w[j-10],z[i-4]]).all():
            continue
        first = sorted(gaps[j:j+3])[1]
        last = sorted(gaps[j+3:j+6])[1]
        def outcome(a,b):
            if not good(gaps[j:j+6]):
                return 3
            if lo<=a<=hi:
                return 1
            if lo<=b<=hi and lower<a<upper:
                return 0
            return 2

        mean = sum(recent)/10
        sd = (sum((r-mean)**2 for r in recent)/10)**.5
        v = [w[j],w[j]-w[j-5],sum(sorted(recent)[4:6])/(2*S),sd/S,
             (recent[9]-recent[0])/S,len(y[bisect_right(y,t-10*S):j+1]),
             sum(r>1_500_000_000 for r in gaps[j-20:j]),(hi-lo)/S,(hi2-lo2)/S,
             (mid-mid2)/S,(upper-lower)/S,w[j-5]-w[j-10],z[i],z[i]-z[i-4],
             pace,len(x[bisect_left(x,t-20*S):i+1]),
             sum(r>1_500_000_000 for r in np.diff(x[max(0,i-20):i+1]))]
        rows.append((tag,j,i,int(flag),stale,outcome(first,last),outcome(last,first),v))
    return rows


def full(train,test,k):
    data = [np.asarray([r[-1] for r in group])[:,:k] for group in train+[test]]
    pooled = np.vstack(data[:-1])
    sigma = np.sqrt(np.mean((pooled-pooled.mean(0))**2,axis=0))
    sigma = np.where(sigma<1e-6,1,sigma)
    result = np.zeros((len(test),4),int)
    for group,values in zip(train,data):
        targets = np.array([r[5] for r in group])
        for i in range(0,len(test),256):
            distance = cdist(data[-1][i:i+256]/sigma,values/sigma,'cityblock')
            labels = targets[np.argpartition(distance,11)[:,:12]]
            for c in range(4):
                result[i:i+256,c] += (labels==c).sum(1)
    return result


def losses(vb,vs,real,sham,y,alt):
    votes = vb[0].sum()
    assert votes % 12 == 0 and np.all(vb.sum(1)==votes) and np.all(vs.sum(1)==votes)
    unit = 4*(votes+1)
    total = 20*unit
    def value(p,k):
        assert np.all(p.sum(1)==total)
        delta = p-total*np.eye(4,dtype=int)[k]
        return (delta*delta).sum(1)/total**2

    b,s = (4*vb+1)*20,(4*vs+1)*20
    update = (4*vs+1)*19
    update[:,0] += unit
    a = np.where(real[:,None],update,s)
    stale = np.where(sham[:,None],update,s)
    return [np.mean(value(p,y)[real]) for p in [a,s,b]]+[
        np.mean((value(stale,y)-value(a,y))[real|sham]),
        np.mean((value(s,alt)-value(a,alt))[real])]


if __name__=='__main__':
    runpy.run_path(sys.argv[1])['run'](Path(sys.argv[2]),[0],build,full,losses)
