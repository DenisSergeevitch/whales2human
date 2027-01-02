"""after the first score: how often does the rule for steady clicks accept arrivals without any rhythm? m arrivals at random in 60 s, all from one direction (spread 1.5 degrees), 300 times each: share of minutes with ten steady ones,
by the first reading (any three nearly equal gaps) and by the second and the page (ten consecutive intervals). Then the same for real extra tracks: their clicks a minute. usage: loose.py stem"""
import sys; sys.path.insert(0,'work'); import numpy as np,pandas as pd,beams,tracks2
r=np.random.default_rng(1); print('arrivals a minute | first reading | consecutive rule')
for m in (15,20,30,40,60,80,100,150):
    a=b=0
    for _ in range(300):
        t=np.sort(r.uniform(0,60,m)); z=np.radians(r.normal(0,1.5,m)); e=np.radians(r.normal(0,1.5,m)); u=np.c_[np.cos(z)*np.cos(e),np.sin(z)*np.cos(e),np.sin(e)]; a+=beams.steady(t,u,.35,2.,.15,np.cos(np.radians(4.))).sum()>=10; b+=tracks2.nsteady(t)>=10
    print(f'{m:>4} | {a/3:.0f}% | {b/3:.0f}%')
R=pd.read_csv(sys.argv[1]+'-rhythm.csv'); 
for n,g in (('in the page\'s table',R[R.theirs]),('not in it',R[~R.theirs])): print(n,len(g),'tracks; ten consecutive steady intervals in no window:',(g.ten==0).sum(),'; in fewer than half:',(g.ten<.5).sum(),'; 40 clicks a minute or more',(g.clicks>=40).sum())
