"""one whale of a pair is exchanged for another whale. 'day': of the same day from another recording, by the method of the project's inner_days.py; on its table with seed 0 this gives its published output to the last digit (mean +0.206, 95% below +0.337, p 0.0230).
'other': of another day, by the method of strangers() in far.py. the planned check used whole tracks (after.py, first-run.txt). after the outcome: exploratory. usage: exchange.py day|other"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
z1=lambda s,e:np.clip(s/np.maximum(e,1e-6),-3,3)
def fdrift(t,b,far):
    y=np.degrees(np.unwrap(np.radians(b))); x=(t-t.mean())/60; s=(x*y).sum()/(x*x).sum(); r=y-y.mean()-s*x; v=(r@r)/max(len(t)-2,1); e=np.sqrt((2*max(v,.05**2) if far else v)/(x@x)); return float(np.clip(s/max(e,1e-6),-3,3)),y.mean()
def prep(D,far):
    """pairs on their shared part and all whales on their whole tracks; far=True: error of a drift as in far.py"""
    P=[];W=[]
    for (d,r),g in D.groupby(['station_day','recording'],sort=False):
        w=[(k,h.sort_values('second')) for k,h in g.groupby('whale',sort=False)]; w=[(k,h.second.values.astype(float),h.bearing.values) for k,h in w]
        for k,t,b in w:
            if len(t)>=4: z,m=fdrift(t,b,far); W.append((d,r,m,z))
        for i,(ka,ta,ba) in enumerate(w):
            for kb,tb,bb in w[:i]:
                lo,hi=max(ta[0],tb[0]),min(ta[-1],tb[-1]); p,q=(ta>=lo)&(ta<=hi),(tb>=lo)&(tb<=hi)
                if hi-lo<120 or p.sum()<4 or q.sum()<4: continue
                za,ma=fdrift(ta[p],ba[p],far); zb,mb=fdrift(tb[q],bb[q],far); gap=float(turn(ma-mb))
                if abs(gap)>=12: P.append((d,r,np.cos(np.radians(gap)),za,zb,ma,mb))
    return pd.DataFrame(P,columns='day rec c a b p q'.split()),pd.DataFrame(W,columns='day rec m z'.split())
def exchange(D,far,same,only=None,reps=2000,seed=0,inc=True):
    """the page's way (inner_days.py; strangers in far.py): the whale that goes is replaced by one within 20 degrees of its bearing in the shared part; compared with the score of all pairs"""
    P,W=prep(D,far); P=P[P.rec.isin(only)] if only else P; s=(P.c*P.a*P.b).sum()/(P.c*P.a*P.b).abs().sum(); site=W.day.str[:-8].values; O=[]; ex=[]
    for d,r,c,a,b,p,q in P.itertuples(index=False):
        o=[]
        for keep,gone in ((b,p),(a,q)):
            k=(np.abs(turn(W.m.values-gone))<20)&((W.day.values==d)&(W.rec.values!=r) if same else (W.day.values!=d)&(site==d[:-8]))
            if k.any(): o.append((c*keep,W.z.values[k]))
        O.append(o)
    ok=np.array([len(o)>0 for o in O]); O=[o for o in O if o]; rng=np.random.default_rng(seed); R=np.empty(reps)
    for i in range(reps): y=np.array([k*rng.choice(z) for k,z in (o[rng.integers(len(o))] for o in O)]); R[i]=y.sum()/np.abs(y).sum()
    v=(P.c*P.a*P.b).values; return f'score {s:+.4f} of {len(P)} pairs ({ok.sum()} can be exchanged, {v[ok].sum()/np.abs(v[ok]).sum():+.4f}); exchanged: mean {R.mean():+.4f}, 95% below {np.quantile(R,.95):+.4f}, 97.5% below {np.quantile(R,.975):+.4f}, as high {(R>=s).sum()} of {reps}, p {(1+(R>=s).sum())/(reps+1):.4f}'
if __name__=='__main__':
    same=sys.argv[1]=='day'
    for n,D,on in (('table, all recordings',TA,None),('first run',M,g1),('later run',load('strict3.csv'),g1)):
        for far in (True,False): print(n,'| error of a drift as in far.py' if far else '| plain error',':',exchange(D,far,same,on),flush=True)
