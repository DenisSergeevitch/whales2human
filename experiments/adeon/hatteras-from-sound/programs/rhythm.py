"""after the first score: do the clicks of a track have the rhythm of one whale? For each window of 60 s: number of pairs of consecutive intervals (0.35 to 2 s, a fifth apart at most, arrivals within 0.12 s once), as the page's plan words it ("steady click intervals"),
against the same number of arrivals thrown at random into the same minute (100 times). A track has rhythm if in half of its windows or more the number is above 95% of the random ones. usage: rhythm.py stem"""
import sys; sys.path.insert(0,'work'); import numpy as np,pandas as pd,pace,glob
from numba import njit
s=sys.argv[1]; Z=np.load(s+'-trains.npz'); T=pd.read_csv(s+'-tracks.csv.gz'); X=pd.read_csv(s+'-match.csv'); got=set(zip(X[X.found].recording,X[X.found].mine)); sc=set(zip(X[X.found&X.scored].recording,X[X.found&X.scored].mine)); rng=np.random.default_rng(0); R=[]
@njit(cache=True)
def nst(t):
    last=-9.;p=-1.;n=0
    for x in t:
        if x-last<=.12: continue
        g=x-last; last=x
        if g>.35 and g<2 and p>.35 and p<2 and abs(g-p)<.2*p: n+=1
        p=g
    return n
@njit(cache=True)
def chance(m,reps,seed):
    np.random.seed(seed); o=np.zeros(reps)
    for r in range(reps): o[r]=nst(np.sort(np.random.uniform(0.,60.,m)))
    return o
Q={}
for (rec,w),g in T.groupby(['recording','whale']):
    t=np.sort(Z[f'{rec}|{w}'][:,0]); ok=[];n=[];ten=[]
    for c in g.second:
        x=t[(t>=c-30)&(t<c+30)]; m=len(x)
        if m<5: continue
        if m not in Q: Q[m]=np.quantile(chance(m,400,m),.95)
        k=nst(x); ok.append(k>Q[m]); n.append(m); ten.append(k>=10)
    v=pace.intervals(t)[1]; R.append((rec,w,len(g),np.mean(ok) if ok else 0,np.mean(ten) if ten else 0,np.median(n) if n else 0,len(v),np.median(v) if len(v) else np.nan,(rec,w) in got,(rec,w) in sc))
R=pd.DataFrame(R,columns='recording whale windows rhythm ten clicks steady pace theirs scored'.split()); R.to_csv(s+'-rhythm.csv',index=False)
for n,g in (('in their table',R[R.theirs]),('   of these in a scored pair',R[R.scored]),('not in their table',R[~R.theirs])): print(f'{n}: {len(g)} tracks; with rhythm {np.mean(g.rhythm>=.5):.0%}; ten steady intervals in half of the windows {np.mean(g.ten>=.5):.0%}; windows {g.windows.median():.0f}, clicks a minute {g.clicks.median():.0f}')
print(R[~R.theirs].assign(q=pd.cut(R.clicks,[0,20,40,80,160,2000]),).groupby('q',observed=True).agg(n=('rhythm','size'),rhythm=('rhythm',lambda x:np.mean(x>=.5)),ten=('ten',lambda x:np.mean(x>=.5))).round(2)); print(R[R.theirs].assign(q=pd.cut(R.clicks,[0,20,40,80,160,2000]),).groupby('q',observed=True).agg(n=('rhythm','size'),rhythm=('rhythm',lambda x:np.mean(x>=.5)),ten=('ten',lambda x:np.mean(x>=.5))).round(2))
import chain,score
P=pd.read_csv(s+'-pairs.csv'); K=R.set_index(['recording','whale']); a=np.array([K.rhythm[(r,x)] for r,x in zip(P.recording,P.a)]); b=np.array([K.rhythm[(r,x)] for r,x in zip(P.recording,P.b)]); c=np.array([min(K.ten[(r,x)],K.ten[(r,y)]) for r,x,y in zip(P.recording,P.a,P.b)])
for q in (.5,.3,.7): score.line(f'both tracks with rhythm in {q:.0%} of windows',P[(a>=q)&(b>=q)],True)
score.line('at least one without rhythm (50%)',P[(a<.5)|(b<.5)]); score.line('ten steady in half of the windows, both',P[c>=.5],True)
