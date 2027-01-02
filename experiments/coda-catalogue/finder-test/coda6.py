"""The finder of coda5.py with the ground echo in, and for each find: does the same voice go on clicking outside of it (a piece of a hunting row), and how even is its rhythm."""
import numpy as np, coda, coda5, pickle
from numba import njit
U=pickle.load(open("WORK/mix.pkl","rb"))
@njit(cache=True)
def _around(X,t,s,S):
    """for every click j within 4.5 s outside of the find: mean alikeness to the half of the members most like it. back: best before, best after (up to 2.5 s and up to 4.5 s), the three best of all, and how much of the three best of each member lies outside"""
    n=len(t); c=len(S); a=S[0]; z=S[-1]; r=np.zeros(8); buf=np.zeros(c); top=np.zeros(3); lo=a
    while lo>0 and t[a]-t[lo-1]<4.5: lo-=1
    hi=z
    while hi<n-1 and t[hi+1]-t[z]<4.5: hi+=1
    for j in range(lo,hi+1):
        mem=False; close=False
        for x in range(c):
            if S[x]==j: mem=True
            elif abs(t[S[x]]-t[j])<.02: close=True
        if mem or close: continue
        for x in range(c): buf[x]=coda._l(X,j,S[x])
        b=np.sort(buf); m=b[c//2:].mean()
        if t[j]<t[a]:
            if t[a]-t[j]<2.5: r[0]=max(r[0],m)
            r[2]=max(r[2],m)
        elif t[j]>t[z]:
            if t[j]-t[z]<2.5: r[1]=max(r[1],m)
            r[3]=max(r[3],m)
        else: r[4]=max(r[4],m)
        if m>top[0]: top[0]=m; top.sort()
    r[5]=top.mean()
    # the even step: does a like click stand where the next beat would be, before and after
    g=np.diff(t[S]); step=np.median(g)
    for side in range(2):
        for j in range(lo,hi+1):
            d=(t[a]-t[j]) if side==0 else (t[j]-t[z])
            if d<=.02: continue
            k=np.round(d/step)
            if 1<=k<=3 and abs(d/step-k)<.15:
                for x in range(c): buf[x]=coda._l(X,j,S[x])
                r[6+side]=max(r[6+side],np.sort(buf)[c//2:].mean())
    return r
def find(pr,how):
    """how: 'click' (click only) or 'ground'"""
    R=coda5.find(pr,U[how])
    if not R: return R
    z,C,A,B=pr; X=coda5.mix(C,A,B,U[how]); t,s=z["t"],z["s"].astype("f8")
    for r in R:
        g=r["g"]; r["around"]=_around(X,t,s,np.sort(r["i"]).astype(np.int64)); r["beat"]=[float(np.std(np.log(g))),float(np.log(np.median(g))),float(np.log(g.max())),float(np.log(g.min())),float(np.log(g[-1]/g[0]))]
    return R
