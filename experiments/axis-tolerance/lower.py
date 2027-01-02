"""T-3808. Inner-chord lower bounds for a moving normalized offset."""
from itertools import combinations
from pathlib import Path
import sys
import runpy
import numpy as np

inputs=runpy.run_path(str(Path(__file__).with_name('inputs.py')))
# Each emission relative to A's local reading lies in
# [-0.0005-5/1495, 0.0005-5/1505] seconds.
early=-.0005-5/1495
late=.0005-5/1505
width=late-early
idx=np.array(list(combinations(range(70),3))).T


def pressure(p,ts,d):
    k,z=p.pressure[0]
    r=np.array(z,dtype=float)/1000
    delta=ts[:,None]-(k+np.arange(len(r)))*.1
    hi=r+1+5*np.maximum(abs(delta+early),abs(delta+late))
    return max(0.,float(np.max(-d[:,2]-hi.min(1)))-1e-6)


def lower(ts,labels,offset):
    i,j,k=idx
    u,v=ts[j]-ts[i],ts[k]-ts[j]
    assert min(u.min(),v.min())>width
    vec=offset[k]-offset[i]
    mid=offset[j]-offset[i]
    size=np.sum(vec*vec,1)
    # Project to the full permitted fraction interval.
    r=np.sum(mid*vec,1)/np.where(size>0,size,1)
    f=np.clip(r,(u-width)/(u+v),(u+width)/(u+v))
    err=np.linalg.norm(mid-f[:,None]*vec,axis=1)-1e-6
    cap=(u+width)*(v+width)/2
    bounds=np.maximum(0,(err-4*cap)/2)
    best=bounds.argmax()
    adjacent=k-i==2
    print('consecutive fails at 4,12',*[int(np.sum(adjacent&(err>m*cap))) for m in [4,12]])
    print('largest m all, consecutive',*[f'{x:.6f}' for x in [bounds[best],bounds[adjacent].max()]])
    print('witness (one-based time ranks)',*(idx[:,best]+1),'series',*labels[idx[:,best]])
    for tag in sorted(set(labels)):
        keep=np.all(labels[idx]!=tag,axis=0)
        print('drop',tag,f'{bounds[keep].max():.6f}')


if __name__=='__main__':
    for shift in (0,-1,1):
        p,sel,v=inputs['read'](sys.argv[1],shift)
        t=np.array([float(x)/1000 for x,i,j in sel])
        lines=np.array([n for _,_,n in sel])
        print('sensor sample shift',shift,'vertical lower m',
              *[f'{pressure(p,t,v*np.array([1,1,s])):.6f}' for s in (-1,1)])
        lower(t,lines,v)
        if shift==0:
            print('fixed control')
            lower(t,lines,np.tile([5.,0.,0.],(len(t),1)))
