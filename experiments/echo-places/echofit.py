"""One buoy, all echoes at once: which distance and depth put the surface and seabed echoes where they are heard? Source depth unknown."""
import numpy as np
from norway import *
def bounces(r,z,zr,H):
    d=np.hypot(r,z-zr);L=[z+zr,2*H-z-zr,2*H+z-zr,2*H-z+zr,2*H+z+zr];return np.array([np.hypot(r,l) for l in L])-d
def envelope(h):
    e=np.sqrt((np.abs(h)**2).mean(0));return e
def fit(env,zr,H,c=1470.,rmax=3000.,step=20,tmin=.0012,tmax=None,width=.0002,back=False):
    """env from the direct arrival on, FS samples. returns best r,z,score,map."""
    k=arrival(env);n=int((tmax or 2.2*H/c+.005)*FS)
    x=env[max(0,k-n):k][::-1] if back else env[k:k+n]
    if len(x)<n:x=np.pad(x,(0,n-len(x)),constant_values=np.median(env))
    m=len(x)//step;y=np.log(np.sqrt((x[:m*step].reshape(m,step)**2).mean(1))+1e-12);t=(np.arange(m)+.5)*step/FS
    g=t>tmin;t=t[g];y=y[g];b=np.convolve(np.pad(y,15,mode='edge'),np.ones(31)/31,'valid');y=y-b;y=np.clip(y/y.std(),-1,4);y-=y.mean()
    R=np.geomspace(20,rmax,220);Zs=np.unique(np.r_[np.geomspace(2,max(H-3,4),45)]);S=np.zeros((len(R),len(Zs)))
    for i,r in enumerate(R):
        q=np.stack([bounces(r,z,zr,H) for z in Zs])/c                      # nz x 5
        w=np.maximum(width,.004*H/np.sqrt(r*r+H*H)*H*0+width)
        T=np.exp(-.5*((t[None,None]-q[...,None]-.0002)/w)**2).max(1);T-=T.mean(1,keepdims=True);s=np.sqrt((T**2).sum(1));S[i]=np.where(s>.5,(T@y)/(s+1e-9)/np.sqrt(len(y))*np.sqrt(len(y))/np.sqrt((y**2).sum()),0)
    i,j=np.unravel_index(S.argmax(),S.shape);return R[i],Zs[j],S[i,j],S
