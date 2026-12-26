"""Sound paths bent by a typical water column. Travel times and arrival heights at a lander on the floor (depth H) of the direct sound and of the surface echo, for a whale at depth z, r metres away.
The profile is a plain warm-water one (surface 1530, 1490 m/s near 870 m), an assumption, not a measurement. Rays are arcs in layers of even gradient."""
import numpy as np
Z=np.array([0,100,200,400,600,870,1200.]); V=np.array([1530,1532,1524,1511,1500,1491,1486.])
def legs(p,z0,z1,n=60):
    """horizontal distance and time of a ray with parameter p (cos(angle)/c) between two depths"""
    e=np.linspace(z0,z1,n+1); m=(e[1:]+e[:-1])/2; dz=abs(z1-z0)/n; c=np.interp(m,Z,V); s=np.sqrt(np.clip(1-(p[...,None]*c)**2,1e-12,None)); return (p[...,None]*c/s).sum(-1)*dz,(1/(c*s)).sum(-1)*dz
def table(H,rs,zs):
    """for each range and depth: delay of the echo, height of the direct sound, height of the echo (degrees)"""
    cH=np.interp(H,Z,V); e=np.radians(np.r_[np.linspace(.05,12,500),np.linspace(12.05,89.9,900)]); p=np.cos(e)/cH; T=np.full((3,len(rs),len(zs)),np.nan)
    for j,z in enumerate(zs):
        ok=lambda a:1/p>np.interp(np.linspace(a,H,200),Z,V).max()
        x1,t1=legs(p,z,H); x2,t2=legs(p,0.,H); x3,t3=legs(p,0.,z); x2,t2=x2+x3,t2+t3; g=ok(z); h=ok(0.)
        f=lambda x,y,q:np.interp(rs,x[q][::-1],y[q][::-1],left=np.nan,right=np.nan)
        a,b=f(x1,t1,g),f(x2,t2,h); T[0,:,j]=b-a; T[1,:,j]=np.degrees(f(x1,e,g)); T[2,:,j]=np.degrees(f(x2,e,h))
    return T
if __name__=='__main__':
    import finder; H=868.; rs=np.array([300,800,1500,2000,2500,3000,3500.]); zs=np.array([150,300,450,600,750.]); T=table(H,rs,zs); print('range found with straight paths / true range, and depth found - true depth, when the paths are bent')
    for i,r in enumerate(rs):
        R,z,h,_=finder.fix(T[0,i],np.radians(T[1,i]),H); print(int(r),np.round(h/r,2),np.round(z-zs),'bend of the direct sound, deg',np.round(T[1,i]-np.degrees(np.arctan2(H-zs,r)),1),'echo',np.round(T[2,i]-np.degrees(np.arctan2(H+zs,r)),1))
