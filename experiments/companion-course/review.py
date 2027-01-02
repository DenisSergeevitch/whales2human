"""Checks made after the score, in an internal review by a second agent of the same kind: a weight planted beside the real movement, bootstrap of the weight, and the companion's course alone

    review.py DATA
"""
import sys
import numpy as np, company as c
from tracks import load, rows, motion
T=load(sys.argv[1]+"/GOC/gps.csv"); RR=rows(T); rng=np.random.default_rng(0)
D=c.table(RR,"course"); X,C,Y,E,B,W=D
real,null,p=c.test(D,rng,False,499); print("course real",real,p,c.gain(X,C,Y,E,True)[1:])
def wt(X,C,Y):
    F=np.concatenate([X,C[:,None]],1); return np.linalg.solve(np.einsum("nkx,njx->kj",F,F),np.einsum("nkx,nx->k",F,Y))[-1]
for e in np.unique(E): k=E==e; print("  weight in",e,k.sum(),round(wt(X[k],C[k],Y[k]),3))
def boot(X,C,Y,E,B,n=1000):
    g=np.array([f"{a}{b}" for a,b in zip(E,B)]); u,i=np.unique(g,return_inverse=True); F=np.concatenate([X,C[:,None]],1)
    A=np.zeros((len(u),F.shape[1],F.shape[1])); b=np.zeros((len(u),F.shape[1]))
    np.add.at(A,i,np.einsum("nkx,njx->nkj",F,F)); np.add.at(b,i,np.einsum("nkx,nx->nk",F,Y)); o=[]
    for _ in range(n):
        s=rng.integers(0,len(u),len(u)); o.append(np.linalg.solve(A[s].sum(0),b[s].sum(0))[-1])
    return np.percentile(o,[2.5,50,97.5]).round(3)
print("course weight boot by 6h block",boot(X,C,Y,E,B))
for s in (.1,.2,.3,.4):
    q=c.test((X,C,Y+s*C,E,B,W),rng,False,299); print("  add to REAL Y",s,"gain %.4f p %.3f"%(q[0],q[2]))
# corr of C with own1
print("corr C,own1",(C*X[:,0]).sum()/np.sqrt((C**2).sum()*(X[:,0]**2).sum()))
# companion course alone vs nothing, and own alone
X,C,Y,E,B,W=c.table(RR,"course")
def loo(F):
    e0=e1=0
    for e in np.unique(E):
        k=E==e; M=F[~k].transpose(0,2,1).reshape(-1,F.shape[1]); w=np.linalg.lstsq(M,Y[~k].ravel(),rcond=None)[0]
        e0+=(Y[k]**2).sum(); e1+=((Y[k]-np.einsum("nkx,k->nx",F[k],w))**2).sum()
    return 1-e1/e0
print("explained of next hour: companion alone %.3f, own alone %.3f, both %.3f"%(loo(C[:,None]),loo(X),loo(np.concatenate([X,C[:,None]],1))))
nul=[]
for _ in range(999):
    Z=c.turn(C,B,rng,False)[:,None]; nul.append(loo(Z))
print("  companion alone vs turned: null95 %.3f p %.4f"%(np.percentile(nul,95),(1+(np.array(nul)>=loo(C[:,None])).sum())/1000))
