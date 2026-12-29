"""Exploratory envelope of gains as control forecast and response size change."""
from itertools import groupby, combinations, product
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from score import complete, episodes, inputs, fit, matrices, fmt


def setup(test,predict,current):
    x,y,w,g=matrices(test)
    ridge,delta=predict(x,y[:,2])
    controls=np.array([np.zeros_like(ridge),x[:,[6,8]]*[1,-1],
                       (current-x[:,[0,2]])*[.5,-.5],ridge])
    return x,y,w,controls,delta


def both(sides):
    # Maximum of min(dot(theta,L_U),dot(theta,L_V)) is on a vertex
    # or where the two linear forms agree on an edge of the simplex.
    best=max(min(p) for p in sides)
    for p,q in combinations(sides,2):
        a=p[0]-p[1]
        b=q[0]-q[1]
        if a*b<0:
            h=-b/(a-b)
            x=h*p+(1-h)*q
            assert np.isclose(*x)
            best=max(best,min(x))
    return best


def coefficients(test,predict,current):
    x,y,w,controls,a=setup([r for r in test if complete(r)],predict,current)
    slopes=np.array([(w*a)@(y[:,:2]-b) for b in controls])
    closure=2*slopes.sum(axis=1)
    m=w@(a*a)
    best=max(0,max(closure))
    print("L shallow, deep, closure")
    for name,row,s in zip(['fixed','continue','half return','ridge'],slopes,closure):
        print(name,fmt([*row,s]))
    print("M closure, best scale, best closure gain",fmt([4*m,best/(4*m),best**2/(4*m)]))
    print("best simultaneous L and gain per side",fmt([both(slopes),max(0,both(slopes))**2/m]))
    # Direct loss check for every control at three scales.
    for t in (0.1,1,3):
        for b,s in zip(controls,closure):
            d=(y[:,:2]-b).sum(axis=1)
            assert np.isclose(2*t*s-4*m*t*t,w@(d*d-(d-2*t*a)**2))


def limits(test,predict,current):
    x,y,w,controls,a=setup(test,predict,current)
    observed=np.array([r.after for r in test])
    outer=x[:,[0,2]]
    m=4*(w@(a*a))
    q=2*a

    def evaluate(rad,check=False):
        low=np.where(np.isnan(observed),np.maximum(0,outer-rad),observed)
        high=np.where(np.isnan(observed),np.minimum(1500,outer+rad),observed)
        margin=outer[:,1]-outer[:,0]
        left=low[:,0]-high[:,1]+margin
        right=high[:,0]-low[:,1]+margin
        left,right=np.minimum(q*left,q*right),np.maximum(q*left,q*right)
        lower,upper=w@left,w@right
        base=np.array([(w*q)@b.sum(axis=1) for b in controls])
        if check:
            idx=np.flatnonzero(right>left)
            assert len(idx)<=12
            scores=[]
            for v in product((0,1),repeat=len(idx)):
                z=left.copy()
                z[idx]=np.where(v,right[idx],left[idx])
                scores.append(w@z)
            assert np.allclose([min(scores),max(scores)],[lower,upper])
        slope=upper-min(base)
        return 2*(lower-base[3])-m,2*(upper-base[3])-m,slope,max(0,slope)**2/m
    print("L m, proposed lower and upper gain, best Lcoef, best possible gain")
    for rad in [0,30,60,120,270,540,1500]:
        print(rad,fmt(evaluate(rad,True)))
    for j,kind in enumerate(['proposed lower','proposed upper','best Lcoef']):
        a,b=0,1500
        if evaluate(a)[j]*evaluate(b)[j]>=0:
            print(kind,"no sign change")
            continue
        for _ in range(55):
            mid=(a+b)/2
            if evaluate(mid)[j]*evaluate(0)[j]>0:
                a=mid
            else:
                b=mid
        print(kind,'zero m',fmt([b]))


if __name__=='__main__':
    data=inputs(sys.argv[1])
    for step in (1,-1):
        print('forward' if step==1 else 'reverse')
        rows=episodes(data,step,quiet=True)
        train=[r for r in rows if r.phase=='train' and complete(r)]
        test=[r for r in rows if r.phase=='test']
        predict,current=fit(train)
        coefficients(test,predict,current)
        if step==1:
            print("first issued per test run")
            coefficients([next(g) for _,g in groupby(test,key=lambda r:r.group)],predict,current)
            print("including missing")
            limits(test,predict,current)
