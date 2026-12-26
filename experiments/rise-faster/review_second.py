"""Checks made after the score, in an internal review by a second agent of the same kind: power of the second program

    review_second.py GOC S06
"""
import sys,re,numpy as np
src=open(sys.argv[0].replace("review_second","recount")).read()
a,b=src.split("rng = np.random.default_rng(9)")
sys.argv=[sys.argv[0],sys.argv[1],sys.argv[2]]; exec(a)
rng=np.random.default_rng(1)
def score(g,by,cb=None):
    num=cnt=0
    for w,u in g.items():
        pass
def run(groups,mv):
    num=cnt=0.;
    for g,by in zip(groups,mv):
        for w,u in g.items():
            if len(u)<4 or not [1 for o in g if o!=w and len(g[o])]: continue
            r=rankdata(u[:,2])/len(u); ev=np.sort(np.concatenate([np.r_[v[:,0],v[:,1]]+by[o] for o,v in g.items() if o!=w and len(v)]))
            tu=u[:,0]
            lo=max(min(v[0,0] for o,v in g.items() if o!=w and len(v)),tu[0]); hi=min(max(v[-1,1] for o,v in g.items() if o!=w and len(v)),tu[-1])
            ok=(tu>=lo)&(tu<=hi); x=(np.searchsorted(ev,tu,"right")-np.searchsorted(ev,tu-600)>0)
            x,r=x[ok].astype(float),r[ok]
            if len(x)>2: num+=((x-x.mean())*r).sum(); cnt+=((x-x.mean())**2).sum()
    return num/max(cnt,1e-9)
mv=lambda gs:[{w:rng.choice([-1,1])*rng.uniform(1800,5400) for w in g} for g in gs]
for name,gs in sea.items():
    null=np.array([run(gs,mv(gs)) for _ in range(999)]); cut=np.percentile(null,5)
    for s in (0,.1,.2,.3):
        h=[];e=[]
        for _ in range(200):
            m=mv(gs); P=[]
            for g,by in zip(gs,m):
                q={}
                for w,u in g.items():
                    v=u.copy()
                    evs=[np.r_[o[:,0],o[:,1]]+by[k] for k,o in g.items() if k!=w and len(o)]
                    if evs and len(u):
                        ev=np.sort(np.concatenate(evs)); x=np.searchsorted(ev,u[:,0],"right")-np.searchsorted(ev,u[:,0]-600)>0
                        v[x,2]*=1-s
                    q[w]=v
                P.append(q)
            r=run(P,m); e.append(r); h.append(r<=cut)
        print(name,"second program planted",s,"mean %.3f found %.2f"%(np.mean(e),np.mean(h)),flush=True)
