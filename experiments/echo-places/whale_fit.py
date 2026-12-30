"""One buoy: distance and depth of a whale from the echoes after its clicks. Knows only: stack at this buoy, microphone depth, seabed depth under this buoy."""
from whale_echo import *
R_=np.geomspace(200,5000,130);Z_=np.arange(10,391,10.)
def late(t,m,sm=.006,hp=.12,lo=.025,hi=.62):
    k=int(sm/2e-4)|1;y=np.convolve(np.pad(m,k,'edge'),np.hanning(k+2)[1:-1]/np.hanning(k+2).sum(),'same')[k:-k];s=(t>lo)&(t<hi);t=t[s][::5];y=y[s][::5];n=int(hp/1e-3)|1;b=np.convolve(np.pad(y,n//2,'edge'),np.ones(n)/n,'valid');y=y-b;return t,np.clip(y/(1.48*np.median(np.abs(y))+1e-9),-2,6)
def early(t,m):
    """surface echo: local bump over its own surroundings, delays .8 to 12 ms"""
    s=(t>.0004)&(t<.02);u=t[s];y=m[s];k=9;b=np.convolve(np.pad(y,k,'edge'),np.ones(2*k+1)/(2*k+1),'valid');return u,np.clip((y-b)*8.7/3,-1,3)
def fit_whale(t,S,zr,H,back=False,w=(1.,.5),width=.010,surf=True,shift=0.):
    m=np.median(S,0)
    if back:t,m=-t[::-1],m[::-1]
    tl,yl=late(t,m);yl=yl-yl.mean();r,z=np.meshgrid(R_,Z_,indexing='ij');q=bounces(r,z,zr,H)/C+shift*0
    Q=np.zeros(r.shape);ny=np.sqrt((yl**2).sum())
    T=np.zeros(r.shape+tl.shape)
    for k in(1,2,3,4):T=np.maximum(T,np.exp(-.5*((tl-q[k][...,None]-width*.7)/width)**2)*(1 if k in(1,3) else .8))
    T-=T.mean(-1,keepdims=True);n=np.sqrt((T**2).sum(-1));Q=np.where(n>1,(T@yl)/(n*ny+1e-9),0)
    te,ye=early(t,m);e=np.interp(q[0],te,np.convolve(ye,np.ones(3)/3,'same'),left=0,right=0)/3
    tot=w[0]*Q+w[1]*e*surf;i,j=np.unravel_index(tot.argmax(),tot.shape);return float(R_[i]),float(Z_[j]),float(tot[i,j]),float(Q[i,j])
