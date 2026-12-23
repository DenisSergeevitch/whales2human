"""Independent boundary interpolation, screening, nearest votes and errors."""
from collections import defaultdict
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.spatial.distance import cdist

S = 10**9


def cross(z,h,net):
    angle = length = 0.
    for i in range(1,len(z)):
        dz = abs(z[i]-z[i-1])
        dh = h[i]-h[i-1]
        new = angle+(dh if net else abs(dh))
        if abs(new)>=30:
            boundary = 30 if new>0 else -30
            portion = (boundary-angle)/(new-angle)
            return i-1+portion,length+portion*dz
        length += dz
        angle = new
    return None,None


def construct(api,data,day,b,shift,net):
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
    trigger = check['triggers'](u,t-1)==3
    A,B = [check['seconds'](data[k][1],offsets[k],t) for k in (a,b)]
    valid = check['valid'](*A) & check['valid'](*B)
    valid &= np.max(abs(A[1][:,:20]),axis=1)<=60
    valid &= np.max(abs(B[1][:,:35]),axis=1)<=60
    valid &= np.isfinite(sum(B)[:,:35]).all(axis=1)
    own,shared = [check['posture'](*p) for p in (B,A)]
    info,design = [],[]
    for i in np.flatnonzero(valid):
        q = t[i]
        z = B[0][i,4:35]
        h = np.unwrap(B[2][i,4:35],period=360)
        if abs(h[15]-h[13])<2 or not min(h[15],h[13])<h[14]<max(h[15],h[13]):
            continue
        duration,past = cross(z[15::-1],h[15::-1],net)
        if duration is None:
            continue
        _,future = cross(z[15:],h[15:],net)
        value = 2 if future is None else int(future>=past)
        info.append((q,trigger[i],h[15]>h[14],np.searchsorted([5,10],duration),value))
        count = v.searchsorted(q*S+1)-v.searchsorted((q-10)*S+1)
        env = u.searchsorted((q-8)*S+1)-u.searchsorted((q-20)*S+1)
        end = u.searchsorted((q-1)*S+1)
        middle = sum(sorted(np.diff(u[end-5:end]))[1:3])/(2*S)
        x = [x[i] for x in own]+[duration/15,past/10,count/10,abs(B[3][i,19])/90]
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
    counts = np.ones((len(test),3),int)
    for x,y in training:
        for i in range(0,len(test),64):
            dist = cdist(test[i:i+64],x,'cityblock')
            cut = np.partition(dist,11,axis=1)[:,11:12]
            inside = dist<cut
            equal = dist==cut
            take = inside | (equal & (equal.cumsum(1)<=12-inside.sum(1,keepdims=True)))
            labels = y[np.nonzero(take)[1]].reshape(-1,12)
            for k in range(3):
                counts[i:i+len(take),k] += (labels==k).sum(1)
    return counts


def score(meta,shared,own):
    def cost(x):
        pred = x/x.sum(1,keepdims=True)
        return 1+(pred*pred).sum(1)-2*pred[np.arange(len(pred)),meta[:,4]]
    update = shared*19+[27,0,0]
    other = shared*19+[0,27,0]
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
