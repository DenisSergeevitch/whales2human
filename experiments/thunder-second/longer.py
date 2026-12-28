"""longer.py HOURS FLASHES positions.csv: asked in the review of T-2866 by @crimeacs, after the outcome was seen, so no vote.
Do the whales stop for a minute or two after the first flash that follows two quiet minutes? The same time after against before, and a loss planted at false times"""
import sys,numpy as np,score as s
K=2000; rng=np.random.default_rng(31); G=[h for h in s.H if len(h['c']) and len(s.times(h))]
def first(h,W):
    t=s.times(h,pad=max(60.,W)); a=h['fl']; a=a[a[:,1]<s.NEAR,0]; return np.array([x for x in t if not ((a<x)&(a>x-120)).any()])
def count(T,W): return np.sum([(s.count(c,t,0,W).sum(),s.count(c,t,-W,0).sum()) for c,t in T],0)
def turn(t,n,W,k): return W+(t-W+k)%(n-2*W)
for W in (20,60,120):
    P=max(60.,W); T=[(h,first(h,W)) for h in G]; T=[(h,t) for h,t in T if len(t)]; a,b=count([(h['c'],t) for h,t in T],W); o=a/b-1
    null=[]; cut=[]
    for _ in range(K):
        F=[(h,turn(t,h['n'],P,rng.uniform(60,h['n']-180))) for h,t in T]; x,y=count([(h['c'],t) for h,t in F],W); null.append(x/y-1); cut.append(x*.9/y-1)
    days=sorted({h['nm'][:8] for h,_ in T}); D=np.array([count([(h['c'],t) for h,t in T if h['nm'][:8]==d],W) for d in days]); q=D[rng.integers(0,len(D),(K*5,len(D)))].sum(1); q=q[:,0]/np.maximum(q[:,1],1)-1
    e=np.percentile(null,2.5); print('%3d s: %+.1f%% (chance %+.1f to %+.1f, one-sided p %.3f; storm days drawn anew %+.1f to %+.1f), %d first flashes, %d clicks before; a loss of 10%% would pass %.0f%% of the time'%(W,100*o,100*e,100*np.percentile(null,97.5),(1+(np.array(null)<=o).sum())/(K+1),*100*np.percentile(q,[2.5,97.5]),sum(len(t) for _,t in T),b,100*np.mean(np.array(cut)<=e)))
