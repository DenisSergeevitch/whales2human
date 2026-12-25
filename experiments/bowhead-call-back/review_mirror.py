"""Reviewer: would "time run backwards" show an answer? Answers added to the real tables, author's program.
  python3 -I review_mirror.py IN"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bowheads as b
SRC=sys.argv[1]; T={s:b.load(SRC,s)[0] for s in '345'}
def planted(f,w=(10,30)):
    out=[]; rng=np.random.default_rng(21)
    for s in '345':
        a=T[s];P=[]
        for v in np.unique(a[:,3]):
            c=a[a[:,3]==v];Z=b.recorders(s,int(v));t=c[:,0]-b.travel(c[:,1:3],Z);o=np.argsort(t);q=(t[o],c[o,1],c[o,2]);q=b.add_answers(*q,f,rng,w) if f else q;xy=np.c_[q[1],q[2]];P.append(np.c_[q[0]+b.travel(xy,Z),xy,np.full(len(xy),v)])
        a=np.vstack(P);out.append(b.reduce(a[np.argsort(a[:,0])],s,None))
    return out
for f in (0,.10,.20,.30):
    rs=planted(f);o=sum(W@r['opening'] for r,W in zip(rs,b.draws(rs,300,np.random.default_rng(3))));v,X,*_=b.judge(rs,200);print(f'answers +{f:.0%}: X {X[0]:.3f} {v} | after opening {o[0,0]:.0f}, before closing {o[0,1]:.0f}, ratio',b.ci(o[:,0]/o[:,1]),flush=True)
