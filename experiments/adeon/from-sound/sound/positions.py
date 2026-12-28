"""Clicks of whales -> places, speeds and depths. The rules of plan.md, part 2 (positions).
A whale's horizontal range is one robust straight line in time over its whole track; its bearing and its delay stay as measured."""
import numpy as np, finder
C=1500.
def line(t,y,it=12):
    """robust straight line (Tukey weights): value at t and slope"""
    m=t.mean(); x=t-m; w=np.ones(len(t)); a=np.median(y); b=0.
    for k in range(it):
        W=w.sum(); mx=(w*x).sum()/W; my=(w*y).sum()/W; sxx=(w*(x-mx)**2).sum(); b=(w*(x-mx)*(y-my)).sum()/sxx if sxx>0 else 0.; a=my-b*mx; r=y-a-b*x; s=1.4826*np.median(np.abs(r))+1e-9; w=np.clip(1-(r/(4.7*s))**2,0,None)**2
        if w.sum()<3: break
    return a,b,m
def depth_from(tau,r,H,c=C):
    """depth whose surface echo comes tau after the click, for a whale r metres away over the ground"""
    # sqrt(r2+(H+z)2)-sqrt(r2+(H-z)2)=c tau -> ellipse: z = (ct/2) sqrt((r2+H2-(ct/2)2)/(H2-(ct/2)2))
    a=c*tau/2; q=(r*r+H*H-a*a)/np.where(H*H-a*a>0,H*H-a*a,np.nan); return a*np.sqrt(q)
def unbend(tau,e,H,it=8):
    """delay and height as they would be on straight paths, if the real paths are bent by the water column of bend.py"""
    import world
    if H!=868.: raise ValueError
    a,b=tau.copy(),np.degrees(e)
    for _ in range(it):
        R,z,r,_=finder.fix(a,np.radians(b),H); r=np.clip(np.where(np.isfinite(r),r,1000.),60,5000); z=np.clip(np.where(np.isfinite(z),z,300.),60,850); T,E1,_=world.look(r,z); ts=(np.hypot(r,H+z)-np.hypot(r,H-z))/C; es=np.degrees(np.arctan2(H-z,r)); g=np.isfinite(T)&np.isfinite(E1); a=np.where(g,tau+ts-T,a); b=np.where(g,np.degrees(e)+es-E1,b)
    return a,np.radians(b)
SPAN=30.   # a speed is the slope of the bearing over the window and SPAN seconds on either side
def whale(t,az,el,tau,H,dur,bent=False):
    """t,az,el: every direct click of the track; tau: delay of its echo. Windows of 30 s from the start of the recording, minutes likewise"""
    o=np.argsort(t); t,az,el,tau=t[o],az[o],el[o],tau[o]
    e=np.radians(finder.smooth(t,el,20.))
    if bent: tau,e=unbend(tau,e,H)
    R,z,r,_=finder.fix(tau,e,H); g=np.isfinite(r)&(r>0)
    a,b,m=line(t[g],r[g]); rng=lambda x:np.maximum(a+b*(np.clip(x,t[0],t[-1])-m),50.)
    zz=depth_from(tau,rng(t),H); A=np.radians(az); nw=int(dur//30); W=np.full((nw,5),np.nan)   # speed, error, bearing, range, depth
    for k in range(nw):
        q=(t>=30*k)&(t<30*k+30); n=q.sum()
        if n<4: continue
        mid=30*k+15.; W[k]=np.nan,np.nan,np.angle(np.exp(1j*A[q]).mean()),rng(mid),np.nanmedian(zz[q])          # a place needs 4 clicks, a speed 12 clicks over 45 s (8 over 15 s if SPAN=0)
        q=(t>=30*k-SPAN)&(t<30*k+30+SPAN); n=q.sum()
        if n<8+SPAN/7.5 or np.ptp(t[q])<15+SPAN: continue
        x=t[q]-t[q].mean(); c0=np.angle(np.exp(1j*A[q]).mean()); y=np.angle(np.exp(1j*(A[q]-c0))); w=np.ones(n)
        for _ in range(6):
            mx=(w*x).sum()/w.sum(); my=(w*y).sum()/w.sum(); sxx=(w*(x-mx)**2).sum(); s=(w*(x-mx)*(y-my)).sum()/sxx; e=y-my-s*(x-mx); q0=1.4826*np.median(np.abs(e))+1e-6; w=1/np.maximum(1,np.abs(e)/(1.5*q0))
        sd=np.sqrt((w*e**2).sum()/max(w.sum()-2,1)); rr=rng(mid)
        W[k,:2]=(s*rr,sd/np.sqrt(sxx)*rr) if abs(s*rr)<=3 else (np.nan,np.nan)      # no hunting whale swims faster than 3 m/s
    return W,float(np.median(rng(t))),b
