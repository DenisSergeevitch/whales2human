"""Second event builder, exhaustive neighbor search and integer losses for T-1598.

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
    rows = []

    def regular(d):
        return min(d)>=200_000_000 and max(d)<=1_500_000_000

    def source(t):
        n = bisect_right(x,t-S)
        if n<9 or not z[n-1]>=100 or x[n-1]+3*S<=t:
            return
        d = [x[k]-x[k-1] for k in range(n-4,n)]
        if regular(d):
            lo,hi = sum(d[:2]),sum(d[2:])
            return n-1,10*hi<=9*lo or 10*hi>=11*lo

    def curve(d):
        return 3*(d[2]+d[3])-sum(d)

    def median(d):
        u = sorted(d)
        return sum(u[len(u)//2-1:len(u)//2+1])/(2*S)

    for j in range(24,len(y)-12,6):
        t = y[j]
        if not w[j]>=100 or any(t-k[0]<60*S or k[-1]-t<12*S for k in (x,y)):
            continue
        d = [y[k]-y[k-1] for k in range(j-19,j+1)]
        short = d[-6:]
        if not regular(short) or curve(short)==0:
            continue
        ref = source(t)
        if ref is None or veto(x,y,t):
            continue
        i,flag = ref
        old = source(t-30*S)
        stale = int(bool(old and old[1]))
        if not np.isfinite([w[j-5],z[i-4]]).all():
            continue
        block = [y[k]-y[k-1] for k in range(j+1,j+7)]
        width = max(short)-min(short)
        after = max(block)-min(block)
        if not regular(block):
            labels = [3]*4
        elif 2*after<width or after>2*width:
            labels = [2]*4
        else:
            first,second,third,fourth = block[1:5]
            pairs = ((second,third),(first,fourth),(first,second),(third,fourth))
            labels = [int(int(curve(short))*int(3*(u+v)-sum(block))<=0) for u,v in pairs]
        mean = sum(d)/20
        sd = (sum((r-mean)**2 for r in d)/20)**.5
        g = list(np.diff(x[max(0,i-20):i+1]))
        v = [w[j],w[j]-w[j-5],median(d),sd/S,(d[-1]-d[0])/S,
             len(y[bisect_right(y,t-10*S):j+1]),sum(r>1_500_000_000 for r in d),
             width/S,curve(short)/(4*S),median(short),(short[-1]-short[0])/S,
             z[i],z[i]-z[i-4],median(g[-8:-4]),len(x[bisect_left(x,t-20*S):i+1]),
             sum(r>1_500_000_000 for r in g)]
        rows.append((tag,j,i,int(flag),stale,*labels,t,v))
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


def losses(vb,vs,y,flags,alt):
    # Denominator 4 * 85 * 20.
    def value(p,k):
        delta = p-6800*np.eye(4,dtype=int)[k]
        return (delta*delta).sum(1)/6800**2

    b,s = (4*vb+1)*20,(4*vs+1)*20
    update = (4*vs+1)*19
    update[:,0] += 340
    real = flags[0]
    a = np.where(real[:,None],update,s)
    out = [np.mean(value(p,y)[real]) for p in [a,s,b]]
    for labels in alt:
        out.append(np.mean((value(s,labels)-value(a,labels))[real]))
    for flag in flags[1:]:
        decoy = np.where(flag[:,None],update,s)
        out.append(np.mean((value(decoy,y)-value(a,y))[real|flag]))
    return out


if __name__=='__main__':
    runpy.run_path(sys.argv[1])['run'](Path(sys.argv[2]),build,full,losses)
