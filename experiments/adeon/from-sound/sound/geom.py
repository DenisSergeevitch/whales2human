"""my own array calibration, vertical, tracks, echoes, whale depths. All rules as in plan.md"""
import numpy as np
from numba import njit
C=1500.
def sym_fit(D,S0,ridge=1.,it=12,tol=.10):
    """ellipsoid d'Sd=1 through delay triplets, pulled softly to S0; returns S and share on it"""
    q=lambda D:np.c_[D[:,0]**2,D[:,1]**2,D[:,2]**2,2*D[:,0]*D[:,1],2*D[:,0]*D[:,2],2*D[:,1]*D[:,2]]
    v=lambda S:np.array([S[0,0],S[1,1],S[2,2],S[0,1],S[0,2],S[1,2]]); m=lambda p:np.array([[p[0],p[3],p[4]],[p[3],p[1],p[5]],[p[4],p[5],p[2]]])
    k=(3000.)**2; Q=q(D)*k; p0=v(S0)/k; p=p0.copy(); t=.3
    for i in range(it):
        r=np.sqrt(np.clip(Q@p,1e-9,None))-1; g=np.abs(r)<t; t=max(tol,t*.75)
        # balance directions: weight by inverse density of coarse direction cells
        u=D[g]@root(m(p)*k).T; c=np.floor((u+1.5)*6).astype(int); key=c[:,0]*400+c[:,1]*20+c[:,2]; _,inv,cnt=np.unique(key,return_inverse=True,return_counts=True); w=1/np.sqrt(cnt[inv])
        lam=ridge*np.sqrt(w.sum())*.05; A=np.r_[Q[g]*w[:,None]**.5,lam*np.eye(6)]; b=np.r_[w**.5,lam*p0]; p=np.linalg.lstsq(A,b,rcond=None)[0]
    r=np.sqrt(np.clip(Q@p,1e-9,None))-1; return m(p)*k,np.mean(np.abs(r)<tol)
def root(S):
    w,V=np.linalg.eigh(S); return V@np.diag(np.sqrt(np.clip(w,1e-12,None)))@V.T
S0=np.eye(3)*(C/.5)**2
def direc(D,S): 
    u=-D@root(S).T; n=np.linalg.norm(u,axis=1); return u/n[:,None],n
def frame(up):
    """rows: x,y,up. x = second array axis laid flat"""
    z=up/np.linalg.norm(up); x=np.array([0,1.,0]); x=x-z*(x@z); x/=np.linalg.norm(x); return np.array([x,np.cross(z,x),z])
def angles(u,up):
    v=u@frame(up).T; return np.degrees(np.arctan2(v[:,1],v[:,0])),np.degrees(np.arcsin(np.clip(v[:,2],-1,1)))
@njit(cache=True)
def support(t,u,win,cosr):
    n=len(t); o=np.zeros(n,np.int64); a=0
    for i in range(n):
        while t[i]-t[a]>win: a+=1
        j=a
        while j<n and t[j]-t[i]<=win:
            if j!=i and u[i,0]*u[j,0]+u[i,1]*u[j,1]+u[i,2]*u[j,2]>cosr: o[i]+=1
            j+=1
    return o
