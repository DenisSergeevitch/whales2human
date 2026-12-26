"""Final gate: the planned model (cue G>=3; richness so far, depth, share of deepest, change over 1 and 3 min;
strata = unit; clustered by unit) and the whole verdict rule, on made-up ascents."""
import os; os.environ.setdefault("OPENBLAS_NUM_THREADS","1"); os.environ.setdefault("OMP_NUM_THREADS","1")
import sys, numpy as np, pandas as pd
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import model
from multiprocessing import Pool
T=pd.read_csv(sys.argv[1])
SEA={s:model.load(T,s) for s in 'ND'}
def paths(sea,H):
    P=[]
    for dv,x in T[T.sea==sea].groupby('dive',sort=False):
        d=x.depth.values; A=model.ascent(d); q=np.full(H,d[A]); q[:A+1]=d[:A+1]; P.append(q)
    return np.array(P)
PA={s:paths(s,SEA[s]['H']) for s in 'ND'}
def feats(d):
    dm=np.maximum.accumulate(d,1); c1=np.diff(d,axis=1,prepend=d[:,:1]); c3=d-np.concatenate([np.repeat(d[:,:1],3,1),d[:,:-3]],1)
    return [d/100,d/np.maximum(dm,1),c1/100,c3/100]
def verdict(u,A,G,R,F,okx):
    from scipy import stats
    X=np.stack([(G>=3)*1.,R]+F,2); ok=(G>=0)&okx
    b,se,p,df,lo=model.wide(u,A,X,ok); q=stats.t.ppf(.975,df)
    s=np.sign(b) if p<=.05 else 0
    b3=model.cox(u,A,X,ok,1,guard=3)[0]
    full=s if s and (np.sign(lo)==s).all() and np.sign(b3)==s else 0
    return b,p,s,full,float(not full and b-q*se>-np.log(2) and b+q*se<np.log(2)),se
def one(a):
    sea,kw,seed=a; rng=np.random.default_rng(10**6+seed); kw=dict(kw)
    S=SEA[sea]; u,A,G,R=model.world(S,rng,**kw)
    # depth paths: a random dive of the same unit
    j=np.array([rng.choice(np.flatnonzero(S['u']==x)) for x in u]); d=PA[sea][j]
    return verdict(u,A,G,R,feats(d),d>=100)
W=[('clock',dict()),('clock, unit factor',dict(frail=.5)),('drift .3',dict(drift=.3)),('drift .6',dict(drift=.6)),('one buzz minute in five missed',dict(miss=.2)),
   ('hazard x1.5',dict(hr=1.5)),('hazard x2',dict(hr=2)),('hazard x2, unit factor',dict(hr=2,frail=.5)),('hazard x3',dict(hr=3)),('hazard x2, one in five missed',dict(hr=2,miss=.2)),('hazard x0.5',dict(hr=.5)),
   ('no link, differs by unit',dict(hsd=.5)),('hazard x2, differs by unit',dict(hr=2,hsd=.5)),('buzzes stop 1 min before climb',dict(cons=1)),('buzzes stop 3 min before climb',dict(cons=3))]
if __name__=='__main__':
    n=int(sys.argv[2]); s0,only=(int(sys.argv[4]),sys.argv[5]) if len(sys.argv)>5 else (0,'')
    print('sea, world: primary p<=.05 (+ / -) | full verdict (+ / -) | no doubling, no halving | median hazard ratio | standard error (middle, 95th percentile)')
    with Pool(4) as P:
        for sea in sys.argv[3]:
            for nm,kw in W:
                if only and nm!=only: continue
                r=np.array(P.map(one,[(sea,kw,s) for s in range(s0,s0+n)],chunksize=5))
                print(sea,nm.ljust(32),f'{(r[:,2]>0).mean():.3f} / {(r[:,2]<0).mean():.3f} | {(r[:,3]>0).mean():.3f} / {(r[:,3]<0).mean():.3f} | {r[:,4].mean():.3f} | {np.exp(np.nanmedian(r[:,0])):.2f} | {np.nanmedian(r[:,5]):.2f}, {np.nanquantile(r[:,5],.95):.2f}',flush=True)
