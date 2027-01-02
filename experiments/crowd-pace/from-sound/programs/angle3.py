"""angle3.py : reading by direction (plan, notes of 05:59, 06:01 and 06:19 UTC). Whales of one real recording can lie closer in direction than whales brought together by lot.
Mixes are weighted within each group so that the direction from the planted whale to the nearest whale of the host is spread as between whales of one recording in pace-development.csv, AMAR384 and AMAR705."""
import os,sys
ROOT=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,ROOT); sys.argv=['score3.py']
from score3 import *
import pandas as pd
T=pd.read_csv(ROOT+'/../../repo/experiments/adeon/pace-development.csv'); T=T[T.recording.str[:7].isin(['AMAR384','AMAR705'])]; real=[[],[],[],[]]; turn=lambda x:abs((x+180)%360-180)
for _,q in T.groupby('recording'):
    z=q.bearing.values
    if 2<=len(z)<=9: real[1 if len(z)==2 else 2 if len(z)<=4 else 3]+=[turn(np.delete(z,k)-z[k]).min() for k in range(len(z))]
bearing=lambda w:float(w['row'][6]); near=np.array([min([turn(bearing(w)-bearing(U[m['rec']][m['lone']]['whales'][0])) for w in U[m['rec']][m['host']]['whales']] or [np.nan]) for m in M]); i,y,xf,xh,pl=rows(); of,oh=others(); ie,ye,xe,_,pe=rows(True); oe,_=others(True); hit=np.zeros(N,bool); hit[i[pl]]=True
for title,edge in (('planned, four steps',[0,10,20,40,181]),('under 6 degrees apart from 6 to 10: the finder cannot part two whales under about 6',[0,6,10,20,40,181])):
    print('\nDIRECTIONS AS IN REAL RECORDINGS,',title); c=np.digitize(near,edge)-1; wa=np.ones(N); n=len(edge)-1
    for k in (1,2,3):
        m=g==k; r=np.histogram(real[k],edge)[0]/len(real[k]); s=np.array([w0[m&(c==q)].sum() for q in range(n)])/w0[m].sum(); print(f'  {G[k]} whales in the host; nearest one {edge[:-1]} degrees and up: whales of one recording ({len(real[k])}) {np.round(r,2)}, mixes {np.round(s,2)}')
        for q in range(n): wa[m&(c==q)]=r[q]/s[q] if s[q] else 0
    verdict(ci(pct(cov(i,xf,y,wa[i])-cov(allm,of,known,wa)),'main'),*PUB[False]); ci(pct(cov(i[pl],xf[pl],y[pl],wa[i[pl]])-cov(i[pl],xf[pl],known[i[pl]],wa[i[pl]])),'a) alone'); verdict(ci(pct(cov(ie,xe,ye,wa[ie])-cov(allm,oe,known,wa)),'even tracks'),*PUB[True])
print('\nBy direction, all hosts with whales'); edge=[0,3,6,10,20,40,181]; c=np.digitize(near,edge)-1
for q in range(6):
    m=(g>0)&(c==q); j=pl&m[i]; d=y[j]-known[i[j]]; v=w0[i[j]]
    if m.any(): print(f'  nearest whale of the host {edge[q]} to {edge[q+1]} degrees: planted found {np.average(hit[m],weights=w0[m]):.1%} of {m.sum()}; interval against alone median {pct(np.median(d)):+.2f}%, mean {pct(np.average(d,weights=v)):+.2f}%, off by over 10%: {np.average(abs(d)>.1,weights=v):.1%} ({(d<-.1).sum()} shorter, {(d>.1).sum()} longer)')
