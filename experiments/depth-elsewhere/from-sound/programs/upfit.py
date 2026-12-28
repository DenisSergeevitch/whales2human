"""second way to the vertical: click and echo must lie in one upright plane AND the echo must come from the elevation that its delay requires.
The first way (calib.vertical) used the planes only; with whales on one side that leaves the lean towards them open.
usage: upfit.py dep H dst.json [start axes: all]"""
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,calib,track
from scipy.optimize import least_squares
C=1500.
def sets(L,S,maxs=600.):
    Z=[]
    for f,z in L:
        g=z['res']<25e-6; u,nn=track.direc(z['d'][g],S); q=np.abs(nn-1)<.15; t=z['t'][g][q]
        if len(t)>=100: Z.append((t,u[q]))
    return Z
def tracks(Z,up,H,tol):
    A=[];n=0
    for t,u in Z:
        W,_=track.whales(t,u,up,H,tolaz=tol,tolel=tol)
        for w in W:
            if not w['sure']: continue
            n+=len(w['t']); e=np.floor(w['t']/20.)
            for k in np.unique(e):   # every 20 s of a track one middle direction of the click, one of the echo, one delay
                m=e==k
                if m.sum()>=4: a=np.median(u[w['i'][m]],0); b=np.median(u[w['j'][m]],0); A.append((*a/np.linalg.norm(a),*b/np.linalg.norm(b),np.median(w['tau'][m]),min(m.sum(),20)))
    return n,np.array(A)
def resid(A,up,H):
    az1,e1=track.angles(A[:,:3],up); az2,e2=track.angles(A[:,3:6],up); ct=C*A[:,6]; s=np.sin(np.radians(e1)); R=(4*H*H-ct**2)/(2*ct+4*H*s); z=H-R*s; p=np.degrees(np.arcsin(np.clip((H+z)/(R+ct),-1,1)))
    return ((az2-az1+180)%360-180)*np.cos(np.radians(e2)),e2-p
def fit(A,up0,H,freeH=False):
    F=track.frame(up0); mk=lambda p:(lambda v:v/np.linalg.norm(v))(F[2]+p[0]*F[0]+p[1]*F[1]); w=np.sqrt(A[:,7]/20)
    def f(p): a,b=resid(A,mk(p),H*(1+p[2]) if freeH else H); return np.r_[a*w,b*w]
    r=least_squares(f,np.zeros(3 if freeH else 2),loss='soft_l1',f_scale=2.); return mk(r.x),H*(1+r.x[2]) if freeH else H
def run(Z,H,up0):
    up=np.array(up0,float); up/=np.linalg.norm(up); h=[]
    for tol in (14.,10.,7.,5.,5.,5.):
        n,A=tracks(Z,up,H,tol)
        if len(A)<6: return None,0,h
        up,_=fit(A,up,H); a,b=resid(A,up,H); h.append((tol,n,len(A),round(float(np.median(np.abs(a))),2),round(float(np.median(np.abs(b))),2),round(float(np.degrees(np.arccos(up[0]))),1)))
    return up,tracks(Z,up,H,5.)[0],h
if __name__=='__main__':
    dep,H,dst=sys.argv[1],float(sys.argv[2]),sys.argv[3]; L=calib.load('out',dep); S,sh,n=calib.shape(L); Z=sets(L,S); G=[(1.,0,0)]+[(np.cos(np.radians(a)),np.sin(np.radians(a))*np.cos(np.radians(b)),np.sin(np.radians(a))*np.sin(np.radians(b))) for a in (15,) for b in range(0,360,60)]; G=(G if len(L)<16 else G[:1])+[json.load(open(f'out/{dep}-calib.json'))['up']]
    best=None
    for g in G:
        up,k,h=run(Z,H,g); print(dep,'start',np.round(g,2),'->',None if up is None else np.round(up,3),'clicks with echo',k,h[-1:] ,flush=True)
        if up is not None and (best is None or k>best[1]): best=(up,k,h)
    up,k,h=best; n_,A=tracks(Z,up,H,5.); u2,H2=fit(A,up,H,True); a,b=resid(A,u2,H2); print(dep,'BEST',np.round(up,3),k,'tilt %.1f'%np.degrees(np.arccos(up[0])),'| floor depth free:',round(H2),'up',np.round(u2,3),'errors %.2f %.2f'%(np.median(np.abs(a)),np.median(np.abs(b))))
    json.dump(dict(S=S.tolist(),up=up.tolist(),share=float(sh),n=n,tracks=k,hist=h,Hfree=H2),open(dst,'w'))
