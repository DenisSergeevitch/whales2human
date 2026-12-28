"""how much do errors in counting whales, and rows made by chance, hide? repair of sim.py. usage: sim2.py audience.csv trials
audience.csv: columns table, mine = whales more than 90 degrees from the slow clicks, in every recording of the drawn sets.
error of a count k: mine less table, drawn from recordings whose table count is k or, if there are fewer than 15 of them, nearest to k; never below 0.
usual design: the true number is the table's, the test sees it with the error. other design: the true number is the table's plus the error, the test sees the table.
chance rows: in a share of the sets the recording with slow clicks is any one of its set."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd,sets
R,bouts,bear=sets.tables(); S=sets.make(list(R.recording),bouts); o=sets.rows(S,bouts,bear); M=max(1+len(c) for *_,c in o); X=np.zeros((len(o),M)); ok=np.zeros((len(o),M),bool)
for i,(r,x,c) in enumerate(o): X[i,:1+len(c)]=[x]+c; ok[i,:1+len(c)]=True
wk=np.unique([r.split('.')[0]+str((pd.to_datetime(r.split('.')[1][:8])-pd.Timestamp('1970-01-01')).days//7) for r,_,_ in o],return_inverse=True)[1]; G=np.eye(wk.max()+1)[wk]; C=pd.read_csv(sys.argv[1]); N=int(sys.argv[2]); rng=np.random.default_rng(17); m0=ok.sum(1)
def pool(k):
    w=0
    while (abs(C.table-k)<=w).sum()<15: w+=1
    q=abs(C.table-k)<=w; return (C.mine-C.table)[q].values
pools={k:pool(k) for k in range(int(X.max())+1)}
def err(n):
    Z=np.broadcast_to(X,(n,)+X.shape).copy()
    for k,p in pools.items(): g=np.broadcast_to(ok&(X==k),Z.shape); Z[g]=np.maximum(k+rng.choice(p,g.sum()),0)
    return Z
def fit(Z,Y):
    b=np.zeros(len(Y)); x=np.take_along_axis(Z,Y[...,None],2)[...,0]
    for _ in range(15):
        p=np.exp(np.clip(b[:,None,None]*Z,-50,50))*ok; p/=p.sum(2,keepdims=True); mu=(p*Z).sum(2); v=((p*Z**2).sum(2)-mu**2).sum(1); g=x-mu; b+=np.clip(g.sum(1)/v,-1,1)
    s=np.sqrt(((g@G)**2).sum(1)*G.shape[1]/(G.shape[1]-1))/v; return np.exp(b),np.exp(b-1.96*s),np.exp(b+1.96*s)
def case(Z,true): p=np.where(ok,true**Z,0); p/=p.sum(2,keepdims=True); return np.minimum((rng.random(p.shape[:2]+(1,))>p.cumsum(2)).sum(2),m0-1)
if __name__=='__main__':
    t=fit(X[None],np.zeros((1,len(X)),int)); print('table: x%.3f (%.2f to %.2f), %d sets, %d trials a line'%(t[0][0],t[1][0],t[2][0],len(X),N)); print('mean error by table count',{k:round(float(p.mean()),2) for k,p in pools.items()})
    for true in (1.,1.15,1.25):
        for lab,e in (('exact counts',0),('usual: seen with error',1),('other: truth with error',2)):
            for share in ((0,.24) if true==1.25 else (0,)):
                q=[]
                for a in range(0,N,250):
                    n=min(250,N-a); Z=np.broadcast_to(X,(n,)+X.shape); T=err(n) if e==2 else Z; V=err(n) if e==1 else Z; Y=case(T,true); r=rng.random(Y.shape)<share; Y=np.where(r,(rng.random(Y.shape)*m0).astype(int),Y); q.append(np.array(fit(V,Y)))
                b,l,u=np.concatenate(q,1); no=(u<1.25)&(l<=1); print(f'true x{true:.2f}, {lab}, chance rows {share:.0%}: median x{np.median(b):.3f}, "no audience effect" {no.mean():.1%} (+-{1.96*np.sqrt(no.mean()*(1-no.mean())/N):.1%}), "audience effect" {np.mean(l>1):.0%}',flush=True)
