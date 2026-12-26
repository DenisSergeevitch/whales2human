"""my own score of a table of whales: deployment,file,depth,range,bearing(deg). usage: score.py table.csv [files.csv group]"""
import pandas as pd,numpy as np,itertools,sys
def usual(d,ref=None):
    ref=d if ref is None else ref; out=np.full(len(d),np.nan)
    X=lambda g:np.c_[np.ones(len(g)),np.log(g.range.clip(lower=50)),np.cos(np.radians(g.bearing)),np.sin(np.radians(g.bearing))]
    for dep,g in d.groupby('deployment'):
        r=ref[ref.deployment==dep]; i=d.index.get_indexer(g.index)
        if len(r)>=15: out[i]=g.depth-X(g)@np.linalg.lstsq(X(r),r.depth,rcond=None)[0]
        elif len(r): out[i]=g.depth-r.depth.mean()
    return out
def score(d,ref=None,B=2000,seed=1,verbose=True,usual_=True):
    d=d.reset_index(drop=True).copy(); d['res']=usual(d,ref) if usual_ else d.depth-d.groupby('deployment').depth.transform('mean')
    R=d if ref is None else ref.reset_index(drop=True).assign(res=lambda q:usual(q))
    t=pd.to_datetime(d.file,format='%Y%m%dT%H%M%S'); d['day']=d.deployment.str[:3]+t.dt.strftime('%Y%m%d')
    P=lambda q:np.c_[q.range*np.cos(np.radians(q.bearing)),q.range*np.sin(np.radians(q.bearing))]
    tr=pd.to_datetime(R.file,format='%Y%m%dT%H%M%S'); xr=P(R); x=P(d); s=np.full(len(d),np.nan)
    for i in range(len(d)):
        m=(R.deployment.values==d.deployment[i])&(np.hypot(*(xr-x[i]).T)<=700)&(np.abs((tr-t[i]).dt.total_seconds().values)>=3*86400)
        if m.sum()>=2: s[i]=d.res[i]-R.res.values[m].mean()
    d['less']=s; rng=np.random.default_rng(seed); res={}
    for col in ('res','less'):
        rows=[(d.day[g.index[0]],d[col][i],d[col][j]) for _,g in d.dropna(subset=[col]).groupby(['deployment','file']) for i,j in itertools.combinations(g.index,2) if abs((d.bearing[i]-d.bearing[j]+180)%360-180)>=15]
        if len(rows)<5: res[col]=(np.nan,)*3+(len(rows),0); continue
        q=pd.DataFrame(rows,columns=['day','a','b'])
        def stat(q):  # each whale counts as often as it is in a pair; symmetric correlation
            a=np.r_[q.a,q.b]; b=np.r_[q.b,q.a]; a0=a-a.mean(); return (a0*(b-b.mean())).mean()/a.var()
        by=[g for _,g in q.groupby('day')]; bs=[stat(pd.concat([by[k] for k in rng.integers(len(by),size=len(by))])) for _ in range(B)]
        res[col]=(stat(q),*np.percentile(bs,[2.5,97.5]),len(q),len(by))
        if verbose: print(f'{col}: {res[col][0]:+.2f} ({res[col][1]:+.2f} to {res[col][2]:+.2f}), {len(q)} pairs on {len(by)} days')
    return res,d
if __name__=='__main__':
    score(pd.read_csv(sys.argv[1]))
