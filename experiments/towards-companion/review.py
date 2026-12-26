"""Checks made after the score, in an internal review by a second agent of the same kind: a pull planted along the true way, and bootstrap of the weight

    review.py DATA
"""
import sys
import numpy as np, company as c
from tracks import load, rows, motion
T=load(sys.argv[1]+"/GOC/gps.csv"); RR=rows(T); rng=np.random.default_rng(0)
def wt(X,C,Y):
    F=np.concatenate([X,C[:,None]],1); return np.linalg.solve(np.einsum("nkx,njx->kj",F,F),np.einsum("nkx,nx->k",F,Y))[-1]
def boot(X,C,Y,E,B,n=1000):
    g=np.array([f"{a}{b}" for a,b in zip(E,B)]); u,i=np.unique(g,return_inverse=True); F=np.concatenate([X,C[:,None]],1)
    A=np.zeros((len(u),F.shape[1],F.shape[1])); b=np.zeros((len(u),F.shape[1]))
    np.add.at(A,i,np.einsum("nkx,njx->nkj",F,F)); np.add.at(b,i,np.einsum("nkx,nx->nk",F,Y)); o=[]
    for _ in range(n):
        s=rng.integers(0,len(u),len(u)); o.append(np.linalg.solve(A[s].sum(0),b[s].sum(0))[-1])
    return np.percentile(o,[2.5,50,97.5]).round(3)
D=c.table(RR,"way"); X,C,Y,E,B,W=D
real,null,p=c.test(D,rng,True,499); print("way real",real,p)
print("way weight boot",boot(X,C,Y,E,B))
for e in np.unique(E): k=E==e; print("  weight in",e,k.sum(),round(wt(X[k],C[k],Y[k]),3) if k.sum()>20 else '')
for s in (.05,.1,.15,.2,.3):
    q=c.test((X,C,Y+s*C,E,B,W),rng,True,299); print("  add to REAL Y",s,"gain %.4f p %.3f"%(q[0],q[2]))
# TOWARDS: true way at time T by interpolating companion track (truth), planted
D=c.table(RR,"way"); X,C,Y,E,B,W=D
tw=[]
names=[]
for r in RR:
    q=[(n["d"],a) for a,n in r["near"].items() if n["d"]<5 and n["way"] is not None]
    if q and r["enc"] is not None: names.append(min(q)[1])
for (b,t),a in zip(W,names):
    u,v=T[a],T[b]; i=np.searchsorted(v[:,0],t);
    tw.append([np.interp(t,u[:,0],u[:,k])-v[i,k] for k in (1,2)])
tw=np.array(tw); print("true gap median km %.2f, measured way median %.2f"%(np.median(np.hypot(*tw.T)),np.median(np.hypot(*C.T))))
w=np.linalg.lstsq(X.transpose(0,2,1).reshape(-1,X.shape[1]),Y.reshape(-1),rcond=None)[0]; own=np.einsum("nkx,k->nx",X,w)
f=X.transpose(0,2,1).reshape(-1,X.shape[1]); res=lambda M:(M-np.einsum("nkx,k->nx",X,np.linalg.lstsq(f,M.reshape(-1),rcond=None)[0]))
a,b=res(C),res(tw); print("corr of measured and true way beyond base %.2f; slope true on measured %.2f"%((a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum()),(a*b).sum()/(a*a).sum()))
for nm,V in (("measured cue (as planned)",C),("true gap at T",tw)):
    for s in (.1,.15,.2,.3):
        h=[c.test((X,C,own+c.turn(Y-own,B,rng,False)+s*V,E,B,W),rng,True,199)[2]<=.01 for _ in range(100)]
        print("  planted along",nm,s,"found %.2f"%np.mean(h),flush=True)
# what pull keeps pairs together? relative motion beyond own past
print("own-residual sd per axis km/h %.2f"%np.sqrt(((Y-own)**2).mean()))
