"""page_two.py : the page's own slope (crowd.slope, written again: whole days drawn, 4,000 times, 98.33%) on all recorders off Virginia to Florida and on the two used here. Published tables only."""
import numpy as np,pandas as pd,os
P=os.path.dirname(os.path.abspath(__file__))+'/../../repo/experiments/crowd-pace/'; A=pd.read_csv(P+'atlantic.csv.gz',dtype=dict(day=str)); A['un']=pd.read_csv(P+'atlantic-even.csv.gz').unevenness; A=A[A.region.str.startswith('Off')]
def slope(t):
    n=t.groupby(['recorder','recording']).interval.transform('size').values; x,y=np.log2(n),np.log(t.interval.values); u=np.unique(t.recorder,return_inverse=True)[1]; c=np.bincount(u); x=x-(np.bincount(u,x)/c)[u]; y=y-(np.bincount(u,y)/c)[u]
    d=np.unique(t.recorder+t.day,return_inverse=True)[1]; m=d.max()+1; S=np.array([np.bincount(d,v,m) for v in (np.ones(len(y)),x,y,x*x,x*y)]); f=lambda s:100*np.expm1((s[4]-s[1]*s[2]/s[0])/(s[3]-s[1]**2/s[0])); rng=np.random.default_rng(0)
    D=np.array([np.bincount(rng.integers(m,size=m),minlength=m) for _ in range(4000)],float); q=np.nanpercentile(f(S@D.T),[50-98.33/2,50+98.33/2]); return f'{f(S.sum(1)):+.2f}% ({q[0]:+.2f} to {q[1]:+.2f}), {len(y)} whales, {m} days'
two=['bleAMAR384','bleAMAR705']
for name,t in (('all tracks',A),('even tracks',A[A.un<.1])):
    for who,k in (('all recorders',t.recorder==t.recorder),('AMAR384 and AMAR705',t.recorder.isin(two)),('AMAR384',t.recorder==two[0]),('AMAR705',t.recorder==two[1]),('the other recorders',~t.recorder.isin(two))): print(f'{name:12s} {who:20s}',slope(t[k]))
for w in (two,):
    t=A[A.recorder.isin(w)]; n=t.groupby(['recorder','recording']).interval.transform('size')-1; print('uneven share on these two by others in the recording',{g:f'{(t.un[k]>=.1).mean():.0%} of {k.sum()}' for g,k in (('0',n==0),('1',n==1),('2-3',(n>1)&(n<4)),('4-7',(n>3)&(n<8)))})
