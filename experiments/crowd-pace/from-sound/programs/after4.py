"""after4.py : exploratory, after the score (the critic's idea, own program). Do the tracks of no whale have a tempo of their own, or that of their host?
Each such track is measured against the geometric mean of the whales counted in its host before mixing, and that difference is put on the interval of the added whale. Then the planned main number again."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.argv=['x',*sys.argv[1:]]
from score3 import *
rng=np.random.default_rng(20261225)
for even in (False,True):
    i,y,xf,xh,pl=rows(even); of,oh=others(even); kn=cov(allm,of,known); print('EVEN TRACKS' if even else 'ALL TRACKS')
    hm=np.array([np.mean(v) if v else np.nan for v in ([np.log(w['interval']) for w in U[m['rec']][m['host']]['whales'] if not even or w['uneven']<.10] for m in M)])
    h=hm[i]; k=np.isnan(h); q=~pl&~k; print(f'  {(~pl).sum()} tracks of no whale, {(~pl&k).sum()} of them in hosts without a counted whale (left as they are)')
    r=ci(pct(cov(i,xf,y)-kn),'planned'); r=ci(pct(cov(i,xf,np.where(q,h,y))-kn),'each has the mean interval of the counted whales of its host'); r=ci(pct(cov(i,xf,np.where(q,y-h+known[i],y))-kn),'each measured against the counted whales of its host'); verdict(r,*PUB[even])
    d=(y-h)[q]; H=np.array([R[j]*1000000+int(day(M[j]['host'])[2:]) for j in i[q]]); u,j=np.unique(H,return_inverse=True); S,C=np.bincount(j,d),np.bincount(j); c=rng.integers(len(u),size=(10000,len(u))); z=pct(S[c].sum(1)/C[c].sum(1)); print(f'  their interval against the counted whales of the same host: {pct(d.mean()):+.1f}% (95%, whole days drawn: {np.percentile(z,2.5):+.1f} to {np.percentile(z,97.5):+.1f}), {q.sum()} tracks on {len(u)} days')
n=np.array([sum(t['which']=='none' for t in m['tracks']) for m in M]); p=np.array([sum(t['which']=='planted' for t in m['tracks']) for m in M]); al=np.array([len(m['tracks']) for m in M])
for z,name in enumerate(G): c=g==z; print(f'  others {name}: tracks of no whale {n[c].sum()}, {n[c].sum()/(n[c].sum()+p[c].sum()):.0%} of the tracks scored, {n[c].sum()/al[c].sum():.0%} of all tracks in the mixes')
