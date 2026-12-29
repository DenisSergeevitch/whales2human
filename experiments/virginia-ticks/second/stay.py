"""Second program: test A, in several readings of the text"""
import os
import json,csv,datetime,collections,numpy as np
S=os.environ['TICKS'].rstrip('/')+'/second/'
sec=lambda n:datetime.datetime.strptime(n[:15],'%Y%m%dT%H%M%S').replace(tzinfo=datetime.timezone.utc).timestamp()/60
def run(limit,window,over,lo=15,hi=70):
    key,by=('interval6','by6') if limit==6 else ('interval','by3'); out={}
    for kind,(a,b) in dict(slow=(1.5,2.9999),slowvote=(1.5,2.0),usual=(.35,1.4)).items():
        res=[]
        for rec in ('VAC2018-510','VAC2019-510'):
            T=[r for r in json.load(open(S+f'trains-{rec}.json')) if r[by] and 'copy' not in r and a<=r[key]<=b]
            s=np.array([sec(r['recording']) for r in T]); w=np.array([r['bearing'] for r in T]); near=lambda x,i:np.abs((w[x]-w[i]+180)%360-180)<=5+1e-6
            for i in range(len(T)):
                d=s-s[i]; j=np.flatnonzero((d>=lo)&(d<=hi))
                if not len(j): continue
                real=near(j,i).any(); ch=[]
                for k in range(-15,16):
                    if k==0: continue
                    e=d-1440*k; q=np.flatnonzero((e>=lo)&(e<=hi)) if window=='same' else np.flatnonzero(np.abs(e)<=70)
                    if len(q): ch.append(near(q,i).any())
                    elif over=='all' and (np.abs(e)<=70+720).any(): ch.append(False)
                res.append((rec+T[i]['recording'][:8],real,np.mean(ch) if ch else np.nan))
        out[kind]=res
    return out
def boot(o,seed=4,n=4000):
    rng=np.random.default_rng(seed); days=sorted({x[0] for v in o.values() for x in v}); at={d:i for i,d in enumerate(days)}; W=rng.multinomial(len(days),np.ones(len(days))/len(days),n); r={}
    for k,v in o.items():
        v=[x for x in v if np.isfinite(x[2])]; A=np.zeros((len(days),3))
        for d,a,b in v: A[at[d]]+=(a,b,1)
        z=W@A; r[k]=((A[:,0].sum()-A[:,1].sum())/A[:,2].sum(),(z[:,0]-z[:,1])/np.maximum(z[:,2],1),A[:,0].sum()/A[:,2].sum(),A[:,1].sum()/A[:,2].sum(),int(A[:,2].sum()),int((A[:,2]>0).sum()))
    return r
for limit in (6,3):
    for window in ('within 70 min','same'):
        for over in ('with trains','all'):
            r=boot(run(limit,window,over)); print(f'intervals up to {limit} s; chance: {window}, days {over}')
            for k,(m,z,a,b,n,d) in r.items(): print(f'   {k:9s} {n} trains {d} days: same direction {a:.2f}, chance {b:.2f}, stay {m:+.2f} ({np.percentile(z,2.5):+.2f} to {np.percentile(z,97.5):+.2f})')
            for k in ('slow','slowvote'):
                z=r[k][1]-r['usual'][1]; lo,hi=np.percentile(z,[2.5,97.5]); sl=np.percentile(r[k][1],2.5); v='sits still' if sl>.25 and lo>0 else 'moves like the whales' if lo<=0<=hi and r[k][0]<=.25 else 'open'; print(f'   {k} less usual {r[k][0]-r["usual"][0]:+.2f} ({lo:+.2f} to {hi:+.2f}): {v}')
