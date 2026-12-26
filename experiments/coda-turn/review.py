"""Checks made after the score, in an internal review by a second agent of the same kind: a common turn planted in the real headings after each bout of codas

    review.py DATA
"""
import sys
import numpy as np, heading_turn as h, coda_turn as ct
RR=h.load(sys.argv[1]+"/S06")
for k in ct.BROKEN: del RR[k]
C=ct.codas(sys.argv[1]+"/retag.csv",RR); rng=np.random.default_rng(0)
N,b=h.news(RR,600); T=ct.rows(RR,N,C)
print(len(T), ct.test(T,C,rng,n=999));
# exclusion: add constant to real y after real codas
y=np.array([r[3] for r in T]); x=ct.cue(T,C,600,{})
for s in (0,.05,.1,.15,.2): print("  add to real",s, "p %.3f"%ct.test(T,C,rng,y=y+s*x,n=999)[3])
# full pipeline: turn both whales by a common angle in the ten minutes after codas of a shifted list
def rot(v,ang):
    c,s=np.cos(ang),np.sin(ang); return np.c_[c*v[:,0]-s*v[:,1],s*v[:,0]+c*v[:,1]]
D={r[1]:(r[4],r[5]) for r in T}
def plant(deg,n=60):
    hit,ef,ex=[],[],[]
    for _ in range(n):
        base={k:rng.uniform(1800,hi-lo-1800) for k,(lo,hi) in D.items()}; M={}
        ang={}
        for d,(lo,hi) in D.items():
            L=hi-lo; c=np.sort((C[d]-lo+base[d])%L+lo)
            # each bout of codas (gap>600 s) is followed by one common lasting change of course, reached over 5 min
            st=c[np.r_[True,np.diff(c)>600]]; a=np.zeros(int(L)+2); g=np.arange(int(L)+2)+lo
            for s0 in st: a+=rng.choice([-1,1])*np.radians(deg)*np.clip((g-s0)/300,0,1)
            ang[d]=a
        for k,(t0,cs,p) in RR.items():
            v=np.diff(cs,axis=0); d=k[:8]
            if d not in D: M[k]=(t0,cs,p); continue
            i=np.clip(np.arange(len(v))+t0-int(D[d][0]),0,len(ang[d])-1); w=rot(v,ang[d][i]); M[k]=(t0,np.r_[[[0,0]],np.cumsum(w,0)],p)
        N2,_=h.news(M,600); T2=ct.rows(M,N2,C); r=ct.test(T2,C,rng,n=199,base=base); y2=np.array([q[3] for q in T2]); hit.append(r[3]<=.02); ef.append(r[0])
    return np.mean(hit),np.mean(ef)
for deg in (0,30,60,90): print("  common lasting turn of",deg,"deg after each coda bout: found %.2f, mean effect %.3f"%plant(deg),flush=True)
