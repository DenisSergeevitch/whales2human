"""Checks made after the score, in an internal review by a second agent of the same kind: a pull planted along the true way, and an interval for the pace at which the distance closes

    review.py DATA
"""
import sys
import numpy as np, again, one_ahead as o, pull
T=again.load(sys.argv[1]+"/GOM/gps.csv"); rng=np.random.default_rng(0)
who,t,X,C,Y=pull.rows(T); v,u=T[o.PAIR[0]],T[o.PAIR[1]]
print("days with both",(min(v[-1,0],u[-1,0])-max(v[0,0],u[0,0]))/24, "blocks",len(np.unique(t//6)))
j=np.abs(u[:,0][None]-v[:,0][:,None]).argmin(1); ok=np.abs(u[j,0]-v[:,0])<1/6; d=np.hypot(*(u[j,1:]-v[:,1:])[ok].T); print("simultaneous",ok.sum(),"share >2km %.2f >5km %.2f"%((d>2).mean(),(d>5).mean()))
print("base run",o.test(X,C,Y,t,rng,499)[:3])
# true gap
tw=[]
for w,tt in zip(who,t):
    b,a=(o.PAIR if w==0 else o.PAIR[::-1]); i=np.searchsorted(T[b][:,0],tt); tw.append([np.interp(tt,T[a][:,0],T[a][:,k])-T[b][i,k] for k in (1,2)])
tw=np.array(tw); f=X.transpose(0,2,1).reshape(-1,X.shape[1]); own=np.einsum("nkx,k->nx",X,np.linalg.lstsq(f,Y.reshape(-1),rcond=None)[0])
a,b=o.rest(X,C),o.rest(X,tw); print("true gap med %.2f way med %.2f corr beyond base %.2f slope %.2f"%(np.median(np.hypot(*tw.T)),np.median(np.hypot(*C.T)),(a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum()),(a*b).sum()/(a*a).sum()))
k=o.folds(t)[0]
def plant(V,s,n=80):
    h=[]
    for _ in range(n):
        z=rng.uniform(0,2*np.pi,k.max()+1)[k]; c,q,e=np.cos(z),np.sin(z),Y-own
        r,w,p,*_=o.test(X,C,own+np.c_[c*e[:,0]-q*e[:,1],q*e[:,0]+c*e[:,1]]+s*V,t,rng,199); h.append((p<=.01 and w>0,p<=.05 and w>0,w))
    h=np.array(h,float); return h.mean(0).round(2)
for s in (.05,.08,.1,.15,.2):
    print("  s",s,"as planned [p.01,p.05,mean w]",plant(o.rest(X,C),s),"true gap",plant(tw,s),flush=True)

# does a pair simulated with a per-whale pull s keep together as the real one? closing at 1..12 h in the recount for a stationary pair with NO single-hour planted approach is not zero: compute expected
v,u=T[o.PAIR[0]],T[o.PAIR[1]]
# joint (both whales) closing of relative vector in one hour, their recount logic, bootstrap by half day
j=np.abs(u[:,0][None]-v[:,0][:,None]).argmin(1); ok=np.abs(u[j,0]-v[:,0])<1/6; t=v[ok,0]; w=(u[j,1:]-v[:,1:])[ok]
rng=np.random.default_rng(0)
for lag in (1,2,3):
    X,Y,B=[],[],[]
    for i in range(1,len(t)):
        if t[i]-t[i-1]>1: continue
        k=np.abs(t-t[i]-lag).argmin()
        if abs(t[k]-t[i]-lag)<.3*min(lag,2) and k>i: X.append(w[i-1]);Y.append(w[k]-w[i]);B.append(int(t[i]//12))
    X,Y,B=map(np.array,(X,Y,B)); n=np.bincount(B-B.min(),(X*Y).sum(1)); dd=np.bincount(B-B.min(),(X*X).sum(1)); q=np.flatnonzero(dd); s=rng.integers(0,len(q),(2000,len(q)))
    print(lag,"h shrink %.2f"%(-n.sum()/dd.sum()),"boot",np.percentile(-n[q][s].sum(1)/dd[q][s].sum(1),[2.5,97.5]).round(2),len(X),len(q))
