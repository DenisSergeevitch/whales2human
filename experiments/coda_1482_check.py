"""Independent boundary interpolation, screening, nearest votes and errors."""
from collections import defaultdict
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.spatial.distance import cdist

S = 10**9


def construct(api,data,day,b,shift,target):
    check = api['other']
    l,r,c = api['PAIRS'][day]
    offsets = {day+l:0,day+r:c+100*shift}
    a = next(k for k in offsets if k!=b)
    u,v = [data[k][0]+offsets[k]*10**7 for k in (a,b)]
    grid = np.arange(max(u[0],v[0])//S,min(u[-1],v[-1])//S+1)
    grid = grid[((grid-60)*S>=max(u[0],v[0])) & ((grid+15)*S<=min(u[-1],v[-1]))]
    signals = check['triggers'](u,grid-1)
    selected = grid[signals!=0]
    t = np.array([s for s in selected if not check['common'](u,v,s)])
    trigger = check['triggers'](u,t-1)==2
    A,B = [check['seconds'](data[k][1],offsets[k],t) for k in (a,b)]
    valid = check['valid'](*A) & check['valid'](*B)
    valid &= np.max(abs(A[1][:,:20]),axis=1)<=60
    valid &= np.max(abs(B[1][:,:35]),axis=1)<=60
    valid &= np.isfinite(sum(B)[:,:35]).all(axis=1)
    own,shared = [check['posture'](*p) for p in (B,A)]
    info,design = [],[]
    for i in np.flatnonzero(valid):
        q = t[i]
        z = B[0][i]
        h = [0.]
        for change in np.diff(B[2][i,:35]):
            h.append(h[-1]+(change+180)%360-180)
        s = 1 if h[19]>h[9] else -1
        heading = [(v-h[9])*s for v in h]
        if heading[19]<15 or any(abs(x)>=15 for x in heading[10:19]):
            continue
        def interpolate(k):
            return z[k]+(z[k-1]-z[k])*(target-heading[k])/(heading[k-1]-heading[k])
        before = interpolate(next(k for k in range(10,20) if heading[k]>=target))
        value = 3
        for k in range(20,35):
            if heading[k]<=target:
                dz = interpolate(k)-before
                value = 0 if dz>1 else 1 if dz< -1 else 2
                break
        info.append((q,trigger[i],s>0,np.sign(z[19]-z[9]),value))
        count = v.searchsorted(q*S+1)-v.searchsorted((q-10)*S+1)
        env = u.searchsorted((q-8)*S+1)-u.searchsorted((q-20)*S+1)
        end = u.searchsorted((q-1)*S+1)
        middle = sum(sorted(np.diff(u[end-5:end]))[1:3])/(2*S)
        x = [x[i] for x in own]+[(z[19]-z[9])/10,np.ptp(h[9:20])/90,
                                        np.ptp(h[:10])/90,(z[19]-before)/10,count/10]
        design.append(x+[x[i] for x in shared]+[middle,env/12])
    return np.array(info,int),np.array(design)


def subsets(meta):
    groups = defaultdict(list)
    keep = np.zeros(len(meta),bool)
    pos = 0
    for i,(t,trigger,sign,stage,label) in enumerate(meta):
        groups[sign,stage].append(i)
        if trigger and t-pos>=15:
            keep[i] = True
            pos = t
    rotated = np.zeros_like(keep)
    for ids in groups.values():
        for i,k in enumerate(ids):
            rotated[k] = meta[ids[i-1],1]
    return rotated,keep


def votes(test,training):
    counts = np.ones((len(test),4),int)
    for x,y in training:
        for i in range(0,len(test),64):
            dist = cdist(test[i:i+64],x,'cityblock')
            cut = np.partition(dist,11,axis=1)[:,11:12]
            inside = dist<cut
            equal = dist==cut
            take = inside | (equal & (equal.cumsum(1)<=12-inside.sum(1,keepdims=True)))
            labels = y[np.nonzero(take)[1]].reshape(-1,12)
            for k in range(4):
                counts[i:i+len(take),k] += (labels==k).sum(1)
    return counts


def score(meta,shared,own):
    def cost(x):
        pred = x/x.sum(1,keepdims=True)
        return 1+(pred*pred).sum(1)-2*pred[np.arange(len(pred)),meta[:,4]]
    update = shared*19+[28,0,0,0]
    other = shared*19+[0,28,0,0]
    def binary(p):
        return 2*(p[:,1]/(p[:,0]+p[:,1])-(meta[:,4]!=0))**2
    return np.column_stack([cost(update),cost(shared),cost(own),cost(other),
                            binary(shared)-binary(update)])


if __name__=='__main__':
    methods = runpy.run_path(sys.argv[1])
    folder = Path(sys.argv[2])
    api = runpy.run_path(str(folder/'coda_1219.py'))
    api['other'] = runpy.run_path(str(folder/'coda_1219_check.py'))
    methods['run'](api,api['load'](*map(Path,sys.argv[3:])),construct,votes,subsets,score)
