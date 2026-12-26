"""my own sets and odds from tables of recordings, bouts and bearings of hunting whales"""
import numpy as np,pandas as pd
from scipy.optimize import minimize_scalar
W='../../repo/experiments/'
def tables(years=(2023,2024)):
    R=pd.concat([pd.read_csv(f'{W}slow-listeners/{y}-recordings.csv').assign(year=y) for y in years]); B=pd.concat([pd.read_csv(f'{W}slow-listeners/{y}-bouts.csv') for y in years]); A=pd.concat([pd.read_csv(f'{W}slow-audience/{y}-around.csv') for y in years])
    bear={r:[float(x) for x in str(b).split()] if isinstance(b,str) else [] for r,b in zip(A.recording,A.bearings)}; bouts={r:g.bearing.tolist() for r,g in B.groupby('recording')}
    return R,bouts,bear
D=lambda a,b:abs((a-b+180)%360-180)
def make(recs,bouts,hours=(1,2)):
    """sets: recording with a bout, controls without one, same minute, 1 or 2 hours away, same recorder"""
    t={r:pd.to_datetime(r.split('.')[1],format='%Y%m%dT%H%M%SZ') for r in recs}; ix={(r.split('.')[0],v):r for r,v in t.items()}; S=[]
    for r in recs:
        if r not in bouts: continue
        c=[]
        for h in hours:
            for s in (-1,1):
                for e in (0,1,-1,2,-2):   # clocks move a second now and then
                    q=ix.get((r.split('.')[0],t[r]+pd.Timedelta(seconds=s*h*3600+e)))
                    if q: break
                if q and q not in bouts: c.append(q)
        if c: S.append((r,c))
    return S
def rows(S,bouts,bear,apart=90,mode='all'):
    o=[]
    for r,c in S:
        k=bouts[r] if mode=='all' else bouts[r][:1]; n=lambda q:sum(all(D(b,x)>apart for x in k) for b in bear.get(q,[])); o.append((r,n(r),[n(q) for q in c]))
    return o
def odds(o):
    f=lambda b:-sum(b*x-np.log(np.exp(b*x)+sum(np.exp(b*y) for y in c)) for _,x,c in o); return np.exp(minimize_scalar(f,bounds=(-2,2),method='bounded').x)
def boot(o,B=400,seed=1):
    wk=[(r.split('.')[0],(pd.to_datetime(r.split('.')[1][:8])-pd.Timestamp('1970-01-01')).days//7) for r,_,_ in o]; g={}
    for k,x in zip(wk,o): g.setdefault(k,[]).append(x)
    g=list(g.values()); q=np.random.default_rng(seed); return np.percentile([odds(sum((g[i] for i in q.integers(len(g),size=len(g))),[])) for _ in range(B)],[2.5,97.5]),len(g)
if __name__=='__main__':
    R,bouts,bear=tables(); S=make(list(R.recording),bouts); o=rows(S,bouts,bear); c,w=boot(o); print('published tables, my program: sets',len(S),'odds x%.3f (%.2f to %.2f)'%(odds(o),*c),'weeks',w,'others %.2f, controls %.2f'%(np.mean([x for _,x,_ in o]),np.mean([np.mean(y) for *_,y in o])))
