"""storms16.py GoMexSpermWhalePresence-2010-2012_wNA.csv kp.txt [--real] : vote of plan-storms.md"""
import sys,csv,datetime as D,numpy as np
from collections import defaultdict
X=defaultdict(dict)
for r in csv.DictReader(open(sys.argv[1],encoding='utf-8-sig')):
    if r['Proportion_Presence'] not in ('NA',''): X[r['Site_HF']][D.date(int(r['Year']),int(r['Month']),int(r['Day']))]=float(r['Proportion_Presence'])
d0=D.date(2010,6,22); n=618; Y=np.full((len(X),n),np.nan)
for i,s in enumerate(sorted(X)):
    for d,v in X[s].items():
        if 0<=(d-d0).days<n: Y[i,(d-d0).days]=v
R=np.full_like(Y,np.nan)
for j in range(n):
    w=Y[:,max(0,j-7):j+8]; ok=np.isfinite(w).sum(1)>=11; R[ok,j]=Y[ok,j]-np.nanmedian(w[ok],1)
y=np.nanmean(R,0); K=np.zeros(n)
for l in open(sys.argv[2]):
    if l[0]!='#':
        v=l.split(); j=(D.date(int(v[0]),int(v[1]),int(v[2]))-d0).days
        if 0<=j<n: K[j]=max(map(float,v[7:15]))
h=K>5.99; hot=h|np.r_[False,h[:-1]]|np.r_[False,False,h[:-2]]; L=np.nanmean(Y); ok=np.isfinite(y)
f=lambda m:100*(y[m&ok].mean()-y[~m&ok].mean())/L
r=np.random.default_rng(6); F=np.array([f(np.roll(hot,s)) for s in r.integers(10,n-10,5000)]); print(len(X),'recorders, mean share %.3f, storm days with the two after %d of %d, error %.1f%%'%(L,hot[ok].sum(),ok.sum(),F.std()))
if '--real' in sys.argv: print('VOTE storm days against the rest %+.1f%%, by chance %+.1f to %+.1f, one-sided p %.4f'%(f(hot),*np.quantile(F,[.025,.975]),(1+(F<=f(hot)).sum())/5001))
