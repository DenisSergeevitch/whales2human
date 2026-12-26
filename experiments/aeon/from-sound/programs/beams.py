"""whales by direction from steady clicks. rules in plan.md"""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../depth'))
import numpy as np,pandas as pd,track
from numba import njit
@njit(cache=True)
def steady(t,u,lo,hi,rel,cosr):
    """a click is steady when it is the middle of three clicks of one direction with nearly equal gaps"""
    n=len(t); ok=np.zeros(n,np.bool_)
    for i in range(n):
        j=i-1; hit=False
        while j>=0 and t[i]-t[j]<=hi and not hit:
            g=t[i]-t[j]
            if g>=lo and u[i,0]*u[j,0]+u[i,1]*u[j,1]+u[i,2]*u[j,2]>cosr:
                k=i+1
                while k<n and t[k]-t[i]<=g*(1+rel):
                    if t[k]-t[i]>=g*(1-rel) and u[i,0]*u[k,0]+u[i,1]*u[k,1]+u[i,2]*u[k,2]>cosr: hit=True; break
                    k+=1
            j-=1
        ok[i]=hit
    return ok
def ring(U,up0=(1.,0,0),k=30):
    """normal of the plane in which most clicks arrive: the axis that puts the largest weight of clicks near the plane"""
    up=np.array(up0,float); w=None
    for s in (25.,18.,12.,8.,8.,8.,8.,8.,8.,8.):
        e=np.degrees(np.arcsin(np.clip(U@up,-1,1))); w=np.exp(-.5*(e/s)**2); az=track.angles(U,up)[0]; b=((az+180)//15).astype(int); c=np.bincount(b,w,minlength=25); w=w/np.maximum(c[b],1e-9)**.5
        m=(U*w[:,None]).T@U; ev,V=np.linalg.eigh(m); z=V[:,0]; up=z*np.sign(z@up)
    return up
def whales(t,az,el,u,dur,width=6.,need=10,step=30.,half=30.,minlen=120.,move=6.):
    ok=steady(t,u,.35,2.,.15,np.cos(np.radians(4.))); t,az=t[ok],az[ok]; S=[]
    for c in np.arange(0,dur+1,step):
        g=np.where((t>=c-half)&(t<c+half))[0]
        if len(g)<need: S.append([]); continue
        a=az[g]; L=[]; free=np.ones(len(a),bool)
        while free.sum()>=need:
            x=np.abs((a[:,None]-a[None,:]+180)%360-180)<=width/2; n=(x&free[None,:]).sum(1)*free; i=n.argmax()
            if n[i]<need: break
            m=x[i]&free; r=np.radians(a[m]); b=np.degrees(np.arctan2(np.median(np.sin(r-np.radians(a[i]))),np.median(np.cos(r-np.radians(a[i])))))+a[i]
            if all(abs((b-q[0]+180)%360-180)>width/2+1 for q in L): L.append(((b+180)%360-180,int(n[i])))
            free&=~(np.abs((a-b+180)%360-180)<=width/2+1)
        S.append(L)
    T=[];done=[]
    for k,L in enumerate(S):
        c=k*step; used=set(); T.sort(key=lambda q:-len(q))
        for q in T:
            pred=q[-1][1]; best=None
            for i,(b,n) in enumerate(L):
                d=abs((b-pred+180)%360-180)
                if i not in used and d<=move and (best is None or d<best[0]): best=(d,i)
            if best: used.add(best[1]); q.append((c,L[best[1]][0],L[best[1]][1]))
        done+=[q for q in T if c-q[-1][0]>step]; T=[q for q in T if c-q[-1][0]<=step]+[[(c,b,n)] for i,(b,n) in enumerate(L) if i not in used]
    return [q for q in done+T if q[-1][0]-q[0][0]>=minlen]
