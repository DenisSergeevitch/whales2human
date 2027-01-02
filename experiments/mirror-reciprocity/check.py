"""Synthetic, bounded perturbations of reconstructed points only."""
from itertools import product
from pathlib import Path
import runpy

import numpy as np

oracle=runpy.run_path(str(Path(__file__).with_name("verify.py")))["oracle"]
h=(-4,-2,-1,0,1,2,4)
v=np.array([x for x in product(h,h,(-1,-.5,0,.5,1)) if any(x)])
t=np.arange(5,56,10)
dt=(t-15)[:,None]
p=np.array([500,800,350])+v[:,None,:]*dt
noise=np.random.default_rng(4194).normal(size=(244,2,6,3))
def norm(x):
    return np.linalg.norm(x,axis=-1)
noise/=norm(noise)[...,None]

def image(a,k,offset):
    b=a.copy()
    b[:,:,k]=offset-a[:,:,k]
    return b

def align(raw,alt,radius,acc):
    if not alt:
        return raw,np.full((2,6),float(radius))
    # Common support, using P at even indices and Q at odd indices only.
    out=np.empty((len(raw),2,4,3))
    errors=np.full((2,4),float(radius))
    for j in (0,1):
        for i in range(1,5):
            if j==i%2:
                out[:,j,i-1]=raw[:,j,i]
            else:
                out[:,j,i-1]=(raw[:,j,i-1]+raw[:,j,i+1])/2
                errors[j,i-1]+=acc*(t[i]-t[i-1])*(t[i+1]-t[i])/2
    return out,errors

def flag(x,e):
    a,b=x[:,0],x[:,1]
    i,j=np.triu_indices(a.shape[1],1)
    if not len(i):
        return np.zeros((len(x),3),dtype=bool)
    w=e.sum(axis=0)
    d=a-b
    mass=w[i]+w[j]
    step=np.abs(norm(a[:,i]-a[:,j])-norm(b[:,i]-b[:,j]))-mass
    reciprocal=np.abs(norm(a[:,i]-b[:,j])-norm(b[:,i]-a[:,j]))-mass
    tilt=(norm(np.cross(d[:,i],d[:,j]))-w[i]*norm(d[:,j])-w[j]*norm(d[:,i])-w[i]*w[j])
    return np.column_stack([np.any(gap>1e-7,axis=1) for gap in (step,reciprocal,tilt)])

def checked(x,e):
    f=flag(x,e)
    scalar=np.array([oracle(a,b,*e) for a,b in x])
    np.testing.assert_array_equal(f,scalar)
    return f

print("grid",len(v),"parallel vx=0",sum(v[:,0]==0))
print("schedule radius panel | step reciprocal parallelism union extra_over_step extra_reciprocal_only extra_parallelism_only unsafe_union vx0_union")
passed=True
total=0
for alt in (False,True):
    for r in (0,5,25,50,100):
        for scene,q in (("side",image(p,0,-800)),("surface",image(p,2,1736)),
                        ("pair",np.broadcast_to([-1300,800,350]+dt*[1,3,-1],p.shape)),
                        ("parallel",p-[1800,0,0])):
            x,e=align(np.stack((p,q),axis=1)+noise*r,alt,r,0)
            f=checked(x,e)
            unprotected=checked(x,0*e)
            total+=2*len(x)
            reject=f.any(axis=1)
            n=int(reject.sum())
            extra=n-int(f[:,0].sum())
            z=int(reject[v[:,0]==0].sum())
            single=f.sum(axis=1)==1
            print("alt" if alt else "full",r,scene,"|",*f.sum(axis=0),n,extra,
                  sum(single&f[:,1]),sum(single&f[:,2]),sum(unprotected.any(axis=1)),z)
            if scene in ("side","surface"):
                passed &= n==0
            if scene=="parallel":
                passed &= z==0
            if scene=="pair" and alt and r==5:
                passed &= n>=122 and extra>=20
                print("primary holds",v[~reject].tolist())
                print("primary equal-speed held / eligible",int(sum((norm(v)==np.sqrt(11))&~reject)),sum(norm(v)==np.sqrt(11)))
accel=p+.5*dt**2*[.1,0,0]
for acc in (0,.1):
    x,e=align(np.stack((accel,image(accel,0,-800)),axis=1),True,0,acc)
    f=checked(x,e)
    total+=len(x)
    n=int(f.any(axis=1).sum())
    print("side accelerating allowance m/s^2",acc,"rejections",n)
    if acc:passed &= n==0
print("vectors of three flags verified",total)
print("primary passed",passed)
