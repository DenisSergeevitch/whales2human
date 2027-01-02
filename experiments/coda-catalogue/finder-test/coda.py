"""Finds codas of 3 to 10 clicks of any rhythm: clicks that are alike ALL TOGETHER (not only each with the next), with silence of that voice before and after."""
import numpy as np
from numba import njit
import whale as w
NEAR,FAR,GAP,STEP=.012,4.5,.9,9.
MOST=14
@njit(fastmath=True,cache=True)
def pairs(t,s,W,P):
    """likeness of every two clicks up to FAR s and STEP dB apart; C[i,k] belongs to i and i+1+k"""
    n=len(t); m=1
    for i in range(n):
        j=i+1
        while j<n and t[j]-t[i]<=FAR: j+=1
        m=max(m,j-i-1)
    C=np.full((n,m),np.float32(0.))
    for i in range(n):
        for k in range(m):
            j=i+1+k
            if j>=n or t[j]-t[i]>FAR: break
            if t[j]-t[i]>NEAR and abs(s[j]-s[i])<=STEP+3: C[i,k]=max(0.,w.like(W,P,i,j)[0])
    return C
@njit(cache=True)
def _l(C,i,j):
    if i>j: i,j=j,i
    k=j-i-1; return C[i,k] if 0<=k<C.shape[1] else np.float32(0.)
@njit(cache=True)
def grow(i,t,s,C,theta,gap):
    """from click i: always the click that is most like all those taken so far"""
    S=np.full(MOST+1,-1); S[0]=i; c=1; lo=hi=i; n=len(t)
    while c<=MOST:
        b=np.float64(theta); q=-1; lev=0.
        for x in range(c): lev+=s[S[x]]/c
        a=lo
        while a>0 and t[lo]-t[a-1]<=gap: a-=1
        for j in range(a,n):
            if t[j]-t[hi]>gap: break
            if abs(s[j]-lev)>STEP: continue
            v=0.; ok=True
            for x in range(c):
                if abs(t[j]-t[S[x]])<.02: ok=False; break
                v+=_l(C,j,S[x])
            if ok and v/c>b: b=v/c; q=j
        if q<0: break
        S[c]=q; c+=1; lo=min(lo,q); hi=max(hi,q)
    return S[:c]
def within(C,S): return float(np.mean([_l(C,a,b) for x,a in enumerate(S) for b in S[x+1:]]))
def find(z,lo=18.,theta=.52,gap=.9,edge=0.,slow=.45):
    k=z["s"]>=lo; t,s,W,K=z["t"][k],z["s"][k].astype("f8"),z["w"][k].astype("f4"),z["k"][k]
    if len(t)<3: return []
    P=w._pulses(W); C=pairs(t,s,W,P); O={}
    for i in range(len(t)):
        S=tuple(sorted(grow(i,t,s,C,theta,gap))); O[S]=O.get(S,0)+1
    R=[]
    for S,v in O.items():
        if len(S)<3: continue
        R.append((within(C,S)*min(1,.5+v/len(S)/2) ,v,S))
    R.sort(key=lambda r:(-r[0]*np.sqrt(min(len(r[2]),12)))); used=np.zeros(len(t),bool); o=[]
    for q,v,S in R:
        S=np.array(S)
        if used[S].any(): continue
        used[S]=True
        if len(S)>10: continue
        # by pulses: same shift as whale.like gives
        T=t[S]; g=np.diff(T); m=np.median(g)
        if m>slow: continue
        col=float(np.median(np.maximum(K[S,4],K[S,5])-np.maximum(K[S,1],K[S,2]))); o.append(dict(T=T,i=S,q=q,votes=v/len(S),s=float(np.median(s[S])),colour=col,g=g))
    return o

@njit(cache=True)
def grow2(i,t,s,C,low,gap,most,bonus):
    """as grow, down to likeness `low`; of all sizes 3 to most the one is taken whose least alike member stands highest over the most alike stranger around it"""
    S=np.full(most+2,-1); S[0]=i; c=1; lo=hi=i; n=len(t); best=-9.; bc=0; bi=0.; bo=0.
    while c<=most+1:
        b=-1.; q=-1; lev=0.
        for x in range(c): lev+=s[S[x]]/c
        a=lo
        while a>0 and t[lo]-t[a-1]<=gap: a-=1
        for j in range(a,n):
            if t[j]-t[hi]>gap: break
            if abs(s[j]-lev)>STEP: continue
            v=0.; ok=True
            for x in range(c):
                if abs(t[j]-t[S[x]])<.02: ok=False; break
                v+=_l(C,j,S[x])
            if ok and v/c>b: b=v/c; q=j
        if 3<=c<=most:
            inner=9.
            for x in range(c):
                v=0.
                for y in range(c):
                    if y!=x: v+=_l(C,S[x],S[y])
                inner=min(inner,v/(c-1))
            outer=max(b,0.); z=inner-outer+bonus*np.log(c)
            if z>best: best=z; bc=c; bi=inner; bo=outer
        if q<0 or b<low: break
        S[c]=q; c+=1; lo=min(lo,q); hi=max(hi,q)
    return S[:bc],best,bi,bo
def find2(z,lo=18.,low=.3,gap=.9,bonus=.05,slow=.45,inner=.45,margin=0.,most=10):
    k=z["s"]>=lo; t,s,W,K=z["t"][k],z["s"][k].astype("f8"),z["w"][k].astype("f4"),z["k"][k]
    if len(t)<3: return []
    P=w._pulses(W); C=pairs(t,s,W,P); O={}
    for i in range(len(t)):
        S,b,a,u=grow2(i,t,s,C,low,gap,most,bonus)
        if len(S): S=tuple(sorted(S)); O.setdefault(S,[b,a,u,0])[3]+=1
    R=sorted(((b,a,u,v,S) for S,(b,a,u,v) in O.items() if a>=inner and a-u>=margin),key=lambda r:-r[0]); used=np.zeros(len(t),bool); o=[]
    for b,a,u,v,S in R:
        S=np.array(S)
        if used[S].any(): continue
        used[S]=True; T=t[S]; g=np.diff(T); m=np.median(g); A,B=np.searchsorted(t,(T[0]-.5,T[-1]+.5))
        if m>slow: continue
        o.append(dict(T=T,i=S,q=b,inner=a,outer=u,votes=v/len(S),s=float(np.median(s[S])),ds=float(np.ptp(s[S])),colour=float(np.median(np.maximum(K[S,4],K[S,5])-np.maximum(K[S,1],K[S,2]))),g=g,crowd=float((B-A-len(S))/(T[-1]-T[0]+1)),within=within(C,S)))
    return o

@njit(cache=True)
def _half(C,j,S,c,share,buf):
    """mean likeness of click j to the share of the members it is most like"""
    m=0
    for x in range(c):
        if S[x]!=j: buf[m]=_l(C,j,S[x]); m+=1
    k=max(1,int(np.ceil(share*m))); b=np.sort(buf[:m])
    return b[m-k:].mean()
@njit(cache=True)
def grow3(i,t,s,C,low,gap,most,bonus,share,rule,m0):
    S=np.full(most+2,-1); S[0]=i; c=1; lo=hi=i; n=len(t); best=-9.; bc=0; bi=0.; bo=0.; buf=np.zeros(most+3)
    while c<=most+1:
        b=-1.; q=-1; lev=0.
        for x in range(c): lev+=s[S[x]]/c
        a=lo
        while a>0 and t[lo]-t[a-1]<=gap: a-=1
        for j in range(a,n):
            if t[j]-t[hi]>gap: break
            if abs(s[j]-lev)>STEP: continue
            ok=True
            for x in range(c):
                if abs(t[j]-t[S[x]])<.02: ok=False; break
            if not ok: continue
            v=_half(C,j,S,c,share,buf)
            if v>b: b=v; q=j
        if 3<=c<=most:
            inner=9.
            for x in range(c): inner=min(inner,_half(C,S[x],S,c,share,buf))
            outer=max(b,0.); z=inner-outer+bonus*np.log(c)
            if z>best or (rule==1 and inner-outer>=m0): best=z; bc=c; bi=inner; bo=outer
        if q<0 or b<low: break
        S[c]=q; c+=1; lo=min(lo,q); hi=max(hi,q)
    return S[:bc],best,bi,bo
def find3(z,lo=18.,low=.3,gap=.9,bonus=.05,slow=.45,inner=.45,margin=0.,most=10,share=.5,rule=0,m0=.1):
    k=z["s"]>=lo; t,s,W,K=z["t"][k],z["s"][k].astype("f8"),z["w"][k].astype("f4"),z["k"][k]
    if len(t)<3: return []
    P=w._pulses(W); C=pairs(t,s,W,P); O={}
    for i in range(len(t)):
        S,b,a,u=grow3(i,t,s,C,low,gap,most,bonus,share,rule,m0)
        if len(S): S=tuple(sorted(S)); O.setdefault(S,[b,a,u,0])[3]+=1
    return pick(O,t,s,K,C,slow,inner,margin)
def pick(O,t,s,K,C,slow,inner,margin):
    R=sorted(((b,a,u,v,S) for S,(b,a,u,v) in O.items() if a>=inner and a-u>=margin),key=lambda r:-r[0]); used=np.zeros(len(t),bool); o=[]
    for b,a,u,v,S in R:
        S=np.array(S)
        if used[S].any(): continue
        used[S]=True; T=t[S]; g=np.diff(T); m=np.median(g); A,B=np.searchsorted(t,(T[0]-.5,T[-1]+.5))
        if m>slow: continue
        o.append(dict(T=T,i=S,q=b,inner=a,outer=u,votes=v/len(S),s=float(np.median(s[S])),ds=float(np.ptp(s[S])),colour=float(np.median(np.maximum(K[S,4],K[S,5])-np.maximum(K[S,1],K[S,2]))),g=g,crowd=float((B-A-len(S))/(T[-1]-T[0]+1)),within=within(C,S)))
    return o
