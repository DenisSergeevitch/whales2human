import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import sys,json,numpy as np,more as q;from real import *
M,m,P=q.M,q.m,q.P;k=sys.argv[1];n=int(sys.argv[2])
LB=np.array([0,4,8,12,18,26,60.]);U=np.arange(-9,60,2.);ON=np.arange(-6,40,1.);OFF=np.arange(10,58,2.)
XX={(a,b):(lambda X:(X,np.linalg.pinv(X)))(np.stack([np.ones(len(U)),-q.sm((U-a)/2),q.sm((U-b)/4)],1)) for a in ON for b in OFF if b>=a+8}
def on(h):
    best=(1e9,0)
    for (a,b),(X,p) in XX.items():
        co=p@h;s=((h-X@co)**2).sum()
        if co[1]>0 and co[2]>0 and s<best[0]:best=(s,a)
    return best[1]
def F(w,boot=0,seed=1):
    t=w.t[P[2]];S=q.slowJ(w);I,D,E=P[0][S],P[3][S],P[4][S];z=t[S]+D/1.5;ld=(D-E)/1.5
    _,e,ok=q.rate(w,I,z);I,z,ld,e=I[ok],z[ok],ld[ok],e[ok]/10;d=np.diff(w.F(I[:,None],z[:,None]+np.arange(-10,61,2.)[None]),axis=1)
    b=np.digitize(ld,LB[1:-1]);u,dk=np.unique(z//86400,return_inverse=True);O=np.zeros((len(u),6,35));W=np.zeros((len(u),6));L=np.zeros((len(u),6));np.add.at(O,(dk,b),d);np.add.at(W,(dk,b),e);np.add.at(L,(dk,b),e*ld)
    def f(i):
        w_=W[i].sum(0);y=np.array([on(h) for h in O[i].sum(0)/w_[:,None]]);x=L[i].sum(0)/w_;return np.polyfit(x,y,1,w=np.sqrt(w_))[0],x,y
    s,x,y=f(slice(None));g=np.random.default_rng(seed);return s,x.round(1).tolist(),y.tolist(),[f(g.integers(0,len(u),len(u)))[0] for _ in range(boot)]
if k=='real':print(json.dumps(F(m,40,n)))
else:
    for z in range(5):
        g=np.random.default_rng(4000+100*n+z)
        if k=='listens':w=world(M,P,k,g);print(json.dumps([k,F(w)[0]]),flush=True);continue
        w=c.Now(M,c.shifts(M,g));w=c.fault(P,w,w,g,np.array([1,1,1,1,1,.6]),1.,c.KM,99,int(k),slow=True)[0]
        _,(A,B)=table(P,w);r=summ(A[0].sum(0),A[1].sum(0));print(json.dumps([k,F(w)[0],r['s'],round(r['gain']),round(r['whale_minus_recorders'])]),flush=True)
