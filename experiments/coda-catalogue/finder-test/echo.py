"""what follows a click: its copies off the ground (1.5 to 14 ms) and off the surface (20 to 450 ms). Two clicks of one whale in one place are followed by the same."""
import numpy as np
from numba import njit

def grid(z,L):
    """for each click: G ground pattern (dB, 52 steps), S surface pattern (2 ms steps), masked where another click as loud stands"""
    t,s=z["t"],z["s"].astype("f8"); dt=step(z,L); at=np.round(t/dt).astype(np.int64); return _grid(L.astype(np.float32)/4.,at,s,dt)
def step(z,L): return .00024
@njit(cache=True)
def _grid(L,at,s,dt):
    n=len(at); G=np.full((n,52),np.float32(0.)); m=215; S=np.full((n,m),np.float32(0.)); M=len(L)
    for i in range(n):
        for k in range(52):
            a=at[i]+6+k
            if a<M: G[i,k]=min(L[a],s[i])
        G[i]-=G[i].mean()
        x=np.zeros(m); ok=np.ones(m,np.bool_)
        for k in range(m):
            a=at[i]+int((.020+.002*k)/dt); e=0.
            for y in range(a,min(a+8,M)): e+=10.**(L[y]/10.)
            x[k]=10*np.log10(max(e/8,1.))
        j=i+1
        while j<n and at[j]-at[i]<int(.46/dt):
            if s[j]>=s[i]-3.:
                k=int(((at[j]-at[i])*dt-.020)/.002)
                for y in range(max(0,k-1),min(m,k+6)): ok[y]=False
            j+=1
        for k in range(m):                     # over the middle of 40 ms around
            if not ok[k]: continue
            v=x[max(0,k-20):k+21][ok[max(0,k-20):k+21]]; S[i,k]=min(max(x[k]-np.median(v),-6.),15.)
    return G,S
@njit(cache=True,fastmath=True)
def corr(A,B,lag):
    best=-1.
    for d in range(-lag,lag+1):
        u=0.;p=1e-6;q=1e-6
        for k in range(max(0,-d),min(len(A),len(A)-d)):
            a=A[k]; b=B[k+d]; u+=a*b; p+=a*a; q+=b*b
        best=max(best,u/np.sqrt(p*q))
    return best
@njit(cache=True)
def pairs2(t,s,G,S,m,far=4.5,near=.012,step=12.):
    n=len(t); A=np.zeros((n,m),np.float32); B=np.zeros((n,m),np.float32)
    for i in range(n):
        for k in range(m):
            j=i+1+k
            if j>=n or t[j]-t[i]>far: break
            if t[j]-t[i]>near and abs(s[j]-s[i])<=step: A[i,k]=corr(G[i],G[j],1); B[i,k]=corr(S[i],S[j],1)
    return A,B
