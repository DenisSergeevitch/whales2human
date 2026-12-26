"""Checks made after the score, in an internal review by a second agent of the same kind: bootstrap of the difference, and agreement weakened in the hours with little joint time

    review.py DATA
"""
import sys
import numpy as np, meet as m
from shared_turn import agree
from tracks import load
T,up=load(sys.argv[1]+"/GOC/gps.csv"),m.surface(sys.argv[1]+"/GOC"); rng=np.random.default_rng(0)
A,B,g,J,U,who,D=m.table(T,up); hi=J>=np.median(J); r,p,c=m.test(A,B,g,hi,rng,1999); print(len(J),r,p,c)
print("blocks",len(np.unique(g)),"encounters by block-day",len(np.unique(g//20)),"pair counts",np.sort(np.unique(who,return_counts=True)[1])[::-1])
u=np.unique(g); bo=[]
for _ in range(3000):
    k=np.concatenate([np.flatnonzero(g==b) for b in rng.choice(u,len(u))]); q=hi[k];
    if q.any() and (~q).any(): bo.append(agree(A[k][q],B[k][q])-agree(A[k][~q],B[k][~q]))
print("block bootstrap of difference",np.percentile(bo,[2.5,50,97.5]).round(2))
# weaken agreement in real 'little' hours (partner replaced in part by a block-turned copy)
for lam in (0,.3,.5,.7,1):
    ps=[];d=[]
    for _ in range(60):
        hh=np.roll(hi,0);
        th=rng.uniform(0,2*np.pi,len(u))[np.searchsorted(u,g)]
        Bt=np.c_[np.cos(th)*B[:,0]-np.sin(th)*B[:,1],np.sin(th)*B[:,0]+np.cos(th)*B[:,1]]
        B2=np.where(hi[:,None],B,np.sqrt(1-lam)*B+np.sqrt(lam)*Bt)
        x=m.test(A,B2,g,hi,rng,199); ps.append(x[1]);d.append(x[0])
    print("  little hours lose",lam,"mean difference %.2f found %.2f"%(np.mean(d),np.mean(np.array(ps)<=.05)),flush=True)
A,B,g,J,U,who,D=m.table(load(sys.argv[1]+"/GOC/gps.csv"),m.surface(sys.argv[1]+"/GOC"))
e=np.array([next(i for i,(lo,hi) in enumerate(m.EDGE) if lo<=b*6+3<hi or lo<=b*6<hi) for b in g]); print("encounters",np.unique(e,return_counts=True),"whales",len({w for x in who for w in x.split('-')}))
k=J<1; print("under 1 min: zero joint",(J==0).sum(),"encounters",np.unique(e[k]),"pairs",np.sort(np.unique(who[k],return_counts=True)[1]),"blocks",np.sort(np.unique(g[k],return_counts=True)[1]))
