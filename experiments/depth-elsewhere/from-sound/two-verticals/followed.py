"""exploratory, asked for in the review of #2987: our fixed score in the recordings in which the table of #2986 follows a whale, and in the others.
Two fits. "all whales": usual depth, strangers and the mean that is taken off come from all whales, as in the main score. "fitted again": each kind of recording by itself, as the first version of the page did without saying so.
followed-2986.csv: the column `whales` of recordings/*.csv.gz of #2986 at 450fb3c0e, for the recordings that are in our sample or in elsewhere.csv.
Blank: that table did not read the recording (46 of our sample, none of the 70 with a scored pair); it counts with the others.
usage, in the folder check.py makes: followed.py"""
import sys,itertools; sys.path.insert(0,'.')
import numpy as np,pandas as pd,score,score2 as S
c=['deployment','file','depth','range','bearing']; key=lambda d:list(zip(d.deployment,d.file)); smp=pd.read_csv('sample.csv'); P=set(key(smp[smp.group=='pairs']))
L=pd.read_csv('followed-2986.csv'); N=dict(zip(key(L),L.whales.fillna(0))); f=lambda q:'%+.2f (%+.2f to %+.2f)'%tuple(q[:3])
new=pd.read_csv('extras-2.csv'); new['bearing']=new.b; old=pd.read_csv('posted.csv'); old=old[(old.turn==0)&old.enter]; page=pd.read_csv('../../repo/experiments/depth-elsewhere/elsewhere.csv')
def rows(d,col): return [(d.day[i],d[col][i],d[col][j]) for _,g in d.dropna(subset=[col]).groupby(['deployment','file']) for i,j in itertools.combinations(g.index,2) if abs((d.bearing[i]-d.bearing[j]+180)%360-180)>=15]
def sums(R,days):   # for each day: number, sum, sum of products, sum of squares, each whale once a pair
    o=np.zeros((len(days),4))
    for day,a,b in R: o[days[day]]+=(2,a+b,2*a*b,a*a+b*b)
    return o
def joint(R,shared,B=4000):   # days drawn once for both kinds, so that the difference has an interval too
    days={x:i for i,x in enumerate(sorted({r[0] for k in R for r in k}))}; Z=[sums(k,days) for k in R]; w=np.vstack([np.ones(len(days)),np.random.default_rng(1).multinomial(len(days),[1/len(days)]*len(days),size=B)]); T=[w@z for z in Z]
    with np.errstate(all='ignore'):
        m=[sum(t[:,1] for t in T)/sum(t[:,0] for t in T)]*2 if shared else [t[:,1]/t[:,0] for t in T]
        r=[(t[:,2]-2*u*t[:,1]+t[:,0]*u*u)/(t[:,3]-2*u*t[:,1]+t[:,0]*u*u) for t,u in zip(T,m)]
    return [(x[0],*np.nanpercentile(x[1:],[2.5,97.5])) for x in (*r,r[1]-r[0])]
for name,d,only in (('ours as posted',old,P),('ours, two verticals',new,P),('the table of the page',page,None)):
    d=d[c].reset_index(drop=True); k=np.array([only is None or z in only for z in key(d)]); h=np.array([N[z]>0 for z in key(d)]); kinds=(('followed',h),('others',~h)); rec=lambda m:len(set(key(d[k&m])))
    D=[score.score(d[k],ref=d,verbose=False)[1]]; D=[D[0][np.array([N[z]>0 for z in key(D[0])])==v].reset_index(drop=True) for v in (True,False)]; A=[score.score(d[k&m],ref=d[m],verbose=False) for _,m in kinds]
    print(f'{name}: whales {k.sum()}, in followed recordings {(k&h).sum()}, in the others {(k&~h).sum()}; recordings {rec(h)} and {rec(~h)}')
    for col in ('res','less'):
        w={'res':'plain','less':'less strangers'}[col]; R=[rows(x,col) for x in D]; a,b,g=joint(R,True); n=lambda r:f'{len(r)} pairs, {len({x[0] for x in r})} days'
        print(f'   {w}, all whales: followed {f(a)}, {n(R[0])} | others {f(b)}, {n(R[1])} | others less followed {f(g)}')
        Q=[x[1] for x in A]; g=joint([rows(x,col) for x in Q],False)[2]; a,b=(x[0][col] for x in A); n=lambda q:'%d pairs, %d days'%q[3:]
        print(f'   {w}, fitted again: followed {f(a)}, {n(a)} | others {f(b)}, {n(b)} | others less followed {f(g)}')
    if name!='ours as posted':   # its bearings were never turned to the table; the fixed score does not depend on that, the other one does
        for v,(kind,m) in zip((True,False),kinds): keep={z for z in key(d) if (N[z]>0)==v and (only is None or z in only)}; S.show(d,f"   page's definitions, all whales, {kind}",only=keep); S.show(d[m],f"   page's definitions, fitted again, {kind}",only=keep)
