"""Independent direct paths, squared systems and exact degeneracies."""
from itertools import product
from math import sqrt
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import numpy as np
from line import exact_range, upper

L=100.
P=np.zeros((4,3))
P[:,0]=[0,-L,L,2*L]


def times(P,x,c):
    return (np.linalg.norm(P-x,axis=1)-np.linalg.norm(x))/c


def singular():
    # Distinct exact sources in the same lag classes.
    for r in (100.,2000.):
        c=1500.
        center=np.array([L/2,0.,0.])
        other=np.array([L/2,sqrt(r*r-(L/2)**2),0.])
        far_speed=c*(sqrt(r*r+2*L*L)-r)/L
        assert np.max(abs(times(P,center,c)-times(P,other,far_speed)))<1e-10
    for x in (-1000.,-100.,-50.,0.,50.,100.,200.,2000.):
        _,p,q,z=times(P,np.array([x,0.,0.]),100.)
        D=p+3*q-z
        if x<=-L or x>=2*L or x==L/2:
            assert D==0
        else:
            assert abs(exact_range(L,p,q,z)-abs(x))<1e-8
    # Same distance and projection but different azimuth.
    x,y=[10.,5.,0.],[10.,0.,5.]
    assert np.allclose(times(P,x,1500.),times(P,y,1500.))
    print('boundary, both axial rays, zero lags, receiver sites and azimuth checks passed')


def ambiguity():
    for angle in (0,1,45,90,179,180,'repeat','zero'):
        u=np.array([1.,0.,0.])
        theta=np.radians(angle if isinstance(angle,int) else 0)
        v=np.array([np.cos(theta),np.sin(theta),0.])
        d,e=100.,200.
        if angle=='repeat':
            e=d
        if angle=='zero':
            e=0.
        locations=np.stack((np.zeros(3),d*u,e*v))
        r=1000.
        if theta==0:
            source,ratio=-r*u,1.
        else:
            while True:
                ratio=(d+e)/(np.hypot(2*r,d+e)+2*r)
                proj=(d-e)*(1-ratio*ratio)/4
                y=2*proj*(u-v)/np.sum((u-v)**2)
                if y@y<=r*r:
                    break
                r*=2
            source=y+np.array([0.,0.,sqrt(r*r-y@y)])
        earlier=times(locations,np.zeros(3),1500.)
        other=times(locations,source,1500.*ratio)
        err=np.max(abs(earlier-other))
        print(angle,'radius',r,'speed ratio',f'{ratio:.7f}','time residual',f'{err:.3g}')
        assert err<1e-10


def exclusions(mark,error):
    p,q,z=(mark[:,1:]-mark[:,0,None]).T
    p-=2*error
    q-=2*error
    z+=2*error
    D=p+3*q-z
    F=z*z-p*p-3*q*q
    B=(p+q)*D/2
    valid=(p>0)&(q>0)&(z>4*error)&(D>0)&(F>=0)
    return valid & ((L*F)**2 < 4*30**2*B*(B+F))


def sweep():
    rng=np.random.default_rng(4239)
    n=10000
    error=.0005
    print('radius, cases, near or far errors over 17 perturbations,'
          ' largest scalar and linear recovery errors in range')
    for radius in (0,15,30,49.999,50,50.001,100,200,2000):
        u=rng.normal(size=(n,3))
        u/=np.linalg.norm(u,axis=1,keepdims=True)
        x=radius*np.vstack((u,np.eye(3)[:2],[-1.,0.,0.]))
        speeds=rng.uniform(1400,1600,(len(x),1))
        epoch=rng.uniform(-1,1,(len(x),1))
        marks=np.linalg.norm(P[None,:,:]-x[:,None,:],axis=2)/speeds+epoch
        lags=marks[:,1:]-marks[:,0,None]
        recovery=[]
        if radius<L/2:
            # Use scaled lags to condition a separate 3x3 matrix solve.
            lag=lags*1500/L
            pos=np.broadcast_to(P[1:,0]/L,lag.shape)
            design=np.stack((lag*lag,lag,2*pos),axis=2)
            b=np.linalg.solve(design,(pos*pos)[:,:,None])[:,:,0]
            recovered=L*b[:,1]/(2*np.sqrt(b[:,0]))
            p,q,z=lags.T
            ratio=(z*z-p*p-3*q*q)/(p+3*q-z)
            formula=ratio*L/np.sqrt(2*(p*p+q*q+(p+q)*ratio))
            recovery=[np.max(abs(formula-radius)),np.max(abs(recovered-radius))]
            assert max(recovery)<1e-4
        failures=0
        for signs in product((-1,1),repeat=4):
            verdict=exclusions(marks+error*np.array(signs),error)
            failures+=np.sum(verdict!=(radius<=15))
        noisy=marks+rng.uniform(-error,error,marks.shape)
        verdict=exclusions(noisy,error)
        failures+=np.sum(verdict!=(radius<=15))
        for z,hit in zip(noisy,verdict):
            value=upper(L,*(z[1:]-z[0]),error)
            assert (value is not None and value<30)==hit
        print(radius,len(x),failures,*[f'{v:.4g}' for v in recovery])


if __name__=='__main__':
    singular()
    ambiguity()
    sweep()
