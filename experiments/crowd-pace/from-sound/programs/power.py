"""power.py : how wide is the spread of the main number really, and what do three ways of drawing anew say? Made-up numbers only."""
import sys,numpy as np
from scipy.sparse import csr_matrix
def world(rng,nl,k,nh,mean,sd,loss=0):
    """one recorder: lone whales with their own chance to be found, k hosts of each group"""
    y=.27*rng.normal(size=nl); P=np.clip(rng.normal(mean,sd,nl),0,1); L=[];H=[];G=[];X=[];F=[]
    for g,(lo,hi) in enumerate(((0,0),(1,1),(2,3),(4,7))):
        n=np.array([rng.binomial(rng.integers(lo,hi+1),.8) for _ in range(nh)]); q=rng.normal(0,.1,nh)       # hosts differ in how much they hide
        for i in range(nl):
            j=rng.choice(nh,k,replace=False); L+=[i]*k; H+=list(g*nh+j); G+=[g]*k; X+=list(np.log2(1+n[j])); F+=list(rng.random(k)<P[i]+q[j]*(0<P[i]<1)-loss*y[i]*np.log2(1+n[j]))
    return y,*map(np.array,(L,H,G,X,F))
def slope(w,x,y,f):
    a=w*f; n=a.sum(-1); u=(a*x).sum(-1);v=(a*y).sum(-1); s=((a*x*y).sum(-1)-u*v/n)/((a*x*x).sum(-1)-u*u/n); n=w.sum(-1);u=(w*x).sum(-1);v=(w*y).sum(-1); return s-((w*x*y).sum(-1)-u*v/n)/((w*x*x).sum(-1)-u*u/n)
nl,k,nh,mean,sd,seed=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5]),int(sys.argv[6]); rng=np.random.default_rng(seed); pt=[];S=[]
loss=float(sys.argv[7]) if len(sys.argv)>7 else 0
for t in range(120):
    y,L,H,G,X,F=world(rng,nl,k,nh,mean,sd,loss); Y=y[L]; pt.append(slope(np.ones(len(L)),X,Y,F))
    d=lambda n: np.array([np.bincount(rng.integers(n,size=n),minlength=n) for _ in range(150)],float)
    wl,wh=d(nl)[:,L],np.concatenate([d(nh) for _ in range(4)],1)[:,H]; s=lambda w: slope(w,X,Y,F).std(); S.append((s(wl),s(wh),s(wl*wh)))
pt=np.array(pt); S=np.array(S); e=abs(pt-pt.mean()); print(f'{nl} whales, {k} of {nh} hosts, found {mean}, loss {loss}: true spread {100*pt.std():.3f}% | whales anew {100*S[:,0].mean():.3f}, hosts anew {100*S[:,1].mean():.3f}, both at once {100*S[:,2].mean():.3f} | within 2.39 spreads, wanted 98.3%: larger of the two {np.mean(e<2.39*S[:,:2].max(1)):.1%}, both at once {np.mean(e<2.39*S[:,2]):.1%}; within 1.5, wanted 86.6%: {np.mean(e<1.5*S[:,:2].max(1)):.1%}, {np.mean(e<1.5*S[:,2]):.1%}')
