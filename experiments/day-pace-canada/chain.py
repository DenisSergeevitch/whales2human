"""The search for one whale of T-2184 and T-2565 (air_gun_beat.train, find_whale), compiled with numba. Same numbers, about 190 times faster."""
import os,tempfile
os.environ.setdefault('NUMBA_CACHE_DIR',os.path.join(tempfile.gettempdir(),'chain-cache'))
import numpy as np
from numba import njit
@njit(cache=True)
def _train(t,q):
    n=len(t);gain=np.minimum(q,30.0)/15
    lo=np.searchsorted(t,t-2.2);hi=np.searchsorted(t,t-0.35,side='right');far=np.searchsorted(t,t-10.0)
    start=np.zeros(n+1,np.int64)
    for j in range(n):start[j+1]=start[j]+max(0,hi[j]-lo[j])
    P=np.zeros(start[n]);T=np.zeros(start[n]);B=np.full(start[n],-1,np.int64)
    fresh=np.zeros(n);ff=np.full(n,-1,np.int64);top=np.zeros(n);ta=np.full(n,-1,np.int64);l2=np.log(2.0)
    for j in range(n):
        fresh[j]=gain[j]
        if lo[j]>far[j]:
            m=far[j]
            for x in range(far[j],lo[j]):
                if top[x]>top[m]:m=x
            if top[m]>4:fresh[j]+=top[m]-4;ff[j]=m
        top[j]=fresh[j];bi=-1;bv=-np.inf
        for k in range(max(0,hi[j]-lo[j])):
            i=lo[j]+k;d=np.log(t[j]-t[i]);s=fresh[i]-1.0;h=-1;p=d
            for miss in range(2):
                w=-1;vm=-np.inf
                for c in range(start[i],start[i+1]):
                    v=T[c]-min(((d-miss*l2-P[c])/0.10)**2/2,4.0)-1.5*miss
                    if v>vm:vm=v;w=c-start[i]
                if w>=0 and vm>s:s=vm;h=w;p=d-miss*l2
            s=s+gain[j]-min(((q[j]-q[i])/5)**2/2,3.0)
            e=start[j]+k;P[e]=p;T[e]=s;B[e]=h
            if s>bv:bv=s;bi=k
        if bi>=0 and bv>top[j]:top[j]=bv;ta[j]=bi
    j=0
    for x in range(n):
        if top[x]>top[j]:j=x
    worth=top[j];out=[j];e=ta[j]
    while True:
        if e>=0:
            b=B[start[j]+e];j=lo[j]+e;e=b
        elif ff[j]>=0:
            j=ff[j];e=ta[j]
        else:break
        out.append(j)
    return np.array(out[::-1]),worth
def train(t,q):
    if not len(t):return np.array([],int),0.0
    return _train(np.ascontiguousarray(t,float),np.ascontiguousarray(q,float))
def good(tc):
    if len(tc)<25:return False
    d=np.abs(np.diff(np.log(np.diff(tc))));return bool(tc[-1]-tc[0]>20 and .004<np.median(d)<.15)
def whale(t,q,seed):
    """as air_gun_pause.whale"""
    u0=(q-5.0)*1.5;k,w=train(t,u0)
    if not len(k) or not good(t[k]):return None
    rng=np.random.default_rng([20261223,seed])
    for _ in range(5):
        u=t+rng.uniform(-.5,.5,len(t));o=np.argsort(u)
        if 1.5*train(u[o],u0[o])[1]>=w:return None
    return t[k],u0[k]/1.5+5.0
