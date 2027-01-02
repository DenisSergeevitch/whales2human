"""Made-up whales in the envelope: clicks with surface echoes, added as energy."""
import numpy as np
from flow import RATE
C=1500.
def delay(x,z,H): return (np.sqrt(x**2+(H+z)**2)-np.sqrt(x**2+(H-z)**2))/C
def add(env,g,t0,t1,z0,v,x0,u,H,level,loss):
    """a whale from t0 to t1 (s), depth z0+v t, distance x0+u t; clicks at level dB, echoes fainter by loss +- 4 dB"""
    p=10**(env/40.); t=t0; ici=g.uniform(.5,.9)
    while t<t1:
        s=t-t0; z=np.clip(z0+v*s,3,H-30); d=delay(max(50,x0+u*s),z,H); l=level+g.normal(0,3)
        for at,q in((t,l),(t+d,l-loss+g.normal(0,4))):
            i=int(at*RATE)
            if i+5<len(p): p[i:i+5]+=10**((q-np.array([0,2,5,9,13.]))/10)
        ici=np.clip(ici*np.exp(g.normal(0,.04)),.4,1.3); t+=ici if g.random()>.03 else g.uniform(3,15)
    return np.clip(40*np.log10(p),0,255)
