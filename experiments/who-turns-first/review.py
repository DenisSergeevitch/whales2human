"""Checks made after the score, in an internal review by a second agent of the same kind: a steady delay planted only where the real pair was near, with the agreement of real pairs

    review.py DATA
"""
import sys
import numpy as np, itertools, first as f
from tracks import load
T=load(sys.argv[1]+"/GOC/gps.csv"); rng=np.random.default_rng(0)
names=[x for x in itertools.combinations(T,2) if f.one(T[x[0]],T[x[1]])]
print("real steps/same-time/blocks", [(int(f.one(T[a],T[b])[1]),round(f.one(T[a],T[b])[2],2),int((f.one(T[a],T[b])[0]!=0).sum())) for a,b in names])
for late in (0,10):
    N,S,BL=[],[],[]
    for _ in range(15):
        for x,y in names:
            va,vb=(T[x],T[y]) if rng.random()<.5 else (T[y],T[x]); t=vb[:,0]; i=(t>va[0,0]+7200)&(t<va[-1,0]); t=t[i]
            own=np.cumsum(rng.normal(0,1,(len(t),2))*np.sqrt(np.diff(t,prepend=t[0])/3600)[:,None],0)
            for c in (0,1): own[:,c]-=np.interp(t,t[::12],own[::12,c])
            p=np.array([np.interp(t-late*60,va[:,0],va[:,c]) for c in (1,2)]).T+own+rng.normal(0,.15,(len(t),2))
            r=f.one(va,np.c_[t,p])
            N.append(r[1] if r else 0); S.append(r[2] if r else np.nan); BL.append((r[0]!=0).sum() if r else 0)
    N=np.array(N).reshape(15,-1); print("late",late,"planted steps per pair",N.mean(0).round(), "sum",N.sum(1).mean(),"same-time",np.nanmean(np.array(S).reshape(15,-1),0).round(2),"blocks",np.array(BL).reshape(15,-1).mean(0).round())
# honest power: keep planted near only where the real pair was within 5 km, and match agreement
def sea(late,mult,n=120):
    hit=[]
    for _ in range(n):
        s,null=0,np.zeros(399)
        for x,y in names:
            va,vb=(T[x],T[y]) if rng.random()<.5 else (T[y],T[x]); t=vb[:,0]; i=(t>va[0,0]+7200)&(t<va[-1,0]); t=t[i]
            own=np.cumsum(rng.normal(0,mult,(len(t),2))*np.sqrt(np.diff(t,prepend=t[0])/3600)[:,None],0)
            for c in (0,1): own[:,c]-=np.interp(t,t[::12],own[::12,c])
            p=np.array([np.interp(t-late*60,va[:,0],va[:,c]) for c in (1,2)]).T+own+rng.normal(0,.15,(len(t),2))
            # far away when the real pair was not near
            va0=np.array([np.interp(t,va[:,0],va[:,c]) for c in (1,2)]).T
            far=np.hypot(*(vb[i][:,1:]-va0).T)>=5
            r=one_mask(va,np.c_[t,p],T[x] if va is T[y] else T[y],late)
            if r is not None:
                S.append(r[1]); K.append(r[2]); s+=abs(r[0].sum()); null+=np.abs(rng.choice([-1.,1.],(399,len(r[0])))@r[0])
        hit.append((1+(null>=s-1e-12).sum())/400<=.05)
    return np.mean(hit)
def one_mask(va,vb,vreal,late,lag=1):
    lo,hi=max(va[0,0],vb[0,0]),min(va[-1,0],vb[-1,0]); t=np.arange(np.ceil(lo/1800)*1800,hi,1800)
    if len(t)<16: return None
    a,b,q=f.frame(va,t),f.frame(vb,t),f.frame(vreal,t); A,B=f.news(a),f.news(b)
    near=np.hypot(*(a-q).T)<5
    F,L=np.zeros(len(t)),np.zeros(len(t))
    F[:-1]=np.where(near[:-1],np.nan_to_num((A[:-1]*B[1:]).sum(1)),0); L[1:]=np.where(near[1:],np.nan_to_num((A[1:]*B[:-1]).sum(1)),0)
    k=near&np.isfinite(A).all(1)&np.isfinite(B).all(1)
    if k.sum()<8: return None
    u,i=np.unique((t//21600).astype(int),return_inverse=True); z=np.sqrt((A[k]**2).sum()*(B[k]**2).sum())
    return np.bincount(i,F-L)/z,(A[k]*B[k]).sum()/z,k.sum()
for mult in (1,1.6,2.2):
    for late in (0,5,10,15,20,30):
        S,K=[],[]; h=sea(late,mult); print("real-near-only, wander x",mult,"late",late,"power %.2f"%h,"same-time %.2f"%np.nanmean(S),"steps/pair %.0f"%np.mean(K),flush=True)
