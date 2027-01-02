"""Rebuild full arrival vectors and try to break the analytic bounds."""
from itertools import combinations, product
from math import pi, sqrt
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import near_bounds as exact
import numpy as np
from scipy.optimize import minimize_scalar

TOL=1e-10
AXIS=np.array([1.,0.,0.])


def positions(count,h,L):
    a=np.arange(count)*2*pi/count
    r=sqrt((L-h)*(L+h))
    ring=np.column_stack((np.full(count,h),r*np.cos(a),r*np.sin(a)))
    return np.vstack((np.zeros(3),ring))


def record(P,source,speed,at=0.):
    emission=at-np.linalg.norm(source)/speed
    return emission+np.linalg.norm(P-source,axis=1)/speed


def extremes(row):
    a,b,h,L,v,w=row
    P=positions(2,h,L)
    near=record(P,a*AXIS,w)[1:].mean()
    far=record(P,-b*AXIS,v)[1:].mean()
    return near,far


def collision(row,err):
    a,b,h,L,v,w=row
    P=positions(6,h,L)
    near,far=extremes(row)
    A,B=w*near,v*far
    gap=max(0.,near-far)
    if A<=B:
        # Slide the near source toward the center to match the far lag.
        r=(L*L-B*B)/(2*(h+B))
        vn=vf=v
    elif near<=far:
        r=a
        vn,vf=w,B/near
    else:
        r=a
        vn,vf=w,v
    assert 0<=r<=a+TOL and v<=vn<=w and v-TOL<=vf<=w+TOL
    x=record(P,r*AXIS,vn,-gap/4)
    y=record(P,-b*AXIS,vf,gap/4)
    obs=(x+y)/2
    assert max(abs(obs-x).max(),abs(obs-y).max())<=err+TOL
    return abs(obs-x).max()


def tables():
    cases=overlap=separate=0
    for row in exact.grid():
        cases+=1
        near,far=extremes(row)
        analytic=exact.margin(*row)
        assert abs(near-far-float(analytic))<TOL
        for ms in exact.ERROR_MS:
            if 1000*analytic<=4*ms:
                collision(row,float(ms)/1000)
                overlap+=1
            else:
                assert near-far>4*float(ms)/1000
                separate+=1
        if near>far:
            collision(row,(near-far)/4)
    print('geometries',cases,'separated',separate,'explicit overlaps',overlap)
    print('positive boundaries checked with equality')
    for a,(v,w) in product((5,15),exact.SPEEDS):
        length,delta=exact.best(a,30,v,w)
        def loss(L):
            low,high=extremes((a,30,a,L,v,w))
            return high-low
        if v==w:
            assert loss(100)>loss(1000)>loss(10000)>-float(delta)
        else:
            r=minimize_scalar(loss,bounds=(a+1e-6,5000.),method='bounded')
            assert r.success and abs(r.fun+float(delta))<TOL
            assert abs(r.x-float(length))<1e-4
    print('finite optima by scalar search and known-speed limits checked')


def random_test():
    rng=np.random.default_rng(4235)
    n=10000
    cases=decisions=0
    for v,w in exact.SPEEDS:
        row=(15,30,15,100,v,w)
        low,high=extremes(row)
        for is_near in (True,False):
            u=rng.normal(size=(n,3))
            u/=np.linalg.norm(u,axis=1,keepdims=True)
            radii=rng.uniform(0,15,n) if is_near else rng.uniform(30,2000,n)
            source=u*radii[:,None]
            epochs=rng.uniform(-1,1,(n,1))
            speeds=rng.uniform(v,w,(n,1))
            for count in (2,3):
                P=positions(count,15,100)
                path=np.linalg.norm(P[None,:,:]-source[:,None,:],axis=2)
                times=epochs+path/speeds
                lag=times[:,1:].mean(axis=1)-times[:,0]
                if is_near:
                    assert lag.min()>=low-TOL
                else:
                    assert lag.max()<=high+TOL
                cases+=n
                if low-high>.002:
                    for noise in (rng.uniform(-.0005,.0005,times.shape),
                                  np.r_[-.0005,np.full(count,.0005)],
                                  np.r_[.0005,np.full(count,-.0005)]):
                        z=times+noise
                        test=z[:,1:].mean(axis=1)-z[:,0]>(low+high)/2
                        assert np.all(test==is_near)
                        decisions+=n
    print('direct lag checks',cases,'0.5 ms decisions',decisions,'failures 0')


def arbitrary_errors():
    row=(15,30,15,100,1500,1500)
    low,high=extremes(row)
    for k in (1,2):
        half=2*k+1
        P=positions(2*half,15,100)
        decisions=0
        for origin,near in ((15*AXIS,True),(-30*AXIS,False)):
            good=record(P,origin,1500)
            for sign in (-1,1):
                shifted=good+sign*np.r_[.0005,np.full(2*half,-.0005)]
                for bad in combinations(range(1,2*half+1),k):
                    for wrong in product((-10.,10.),repeat=k):
                        z=shifted.copy()
                        z[list(bad)]=wrong
                        lags=(z[1:1+half]+z[1+half:])/2-z[0]
                        assert (np.median(lags)>(low+high)/2)==near
                        decisions+=1
        print('arbitrary errors',k,'peripherals',2*half,'decisions',decisions,'failures 0')
        # A regular 4k+1 ring. Its 2k+1 common honest channels fit
        # in an open semicircle, leaving k errors in each world.
        P=positions(4*k+1,15,100)
        common=np.r_[1:2*k+2]
        center=P[1+k,1:]/np.linalg.norm(P[1+k,1:])
        tilt=.02
        source=30*np.r_[-np.cos(tilt),-np.sin(tilt)*center]
        late=record(P,source,1500)
        early=record(P,15*AXIS,1500)
        gaps=early[common]-late[common]
        eps=gaps.max()/4
        assert gaps.min()>0 and eps<(low-high)/4
        x=early-eps
        y=late+eps
        obs=(x+y)/2
        obs[2*k+2:3*k+2]=x[2*k+2:3*k+2]
        obs[3*k+2:]=y[3*k+2:]
        assert abs(obs[0]-x[0])<=eps+TOL and abs(obs[0]-y[0])<=eps+TOL
        for true in (x,y):
            assert (abs(obs[1:]-true[1:])>eps+TOL).sum()<=k
        print('peripherals',len(P)-1,'overlap in ms',f'{eps*1000:.7f}',
              'clean limit',f'{(low-high)*250:.7f}')
        # If the reference can be arbitrarily wrong, match all other times.
        y=record(P,-30*AXIS,1500,low-high)
        assert np.max(abs(early[1:]-y[1:]))<TOL
    print('arbitrary reference error can equalize all peripheral times')


if __name__=='__main__':
    tables()
    random_test()
    arbitrary_errors()
