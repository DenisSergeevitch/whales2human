"""Enumerate faces. Independently verify first-order optimality in the full cone."""
from itertools import combinations,groupby
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from scale import setup
from score import episodes,inputs,complete,fit,fmt


def design(rows,predict,current):
    x,y,w,forecasts,a=setup([r for r in rows if complete(r)],predict,current)
    return y[:,:2].sum(axis=1),w,np.column_stack([forecasts.sum(axis=2).T,2*a])


def optimize(rows,allow):
    y,w,B=rows
    best=np.inf
    for n in range(1,5):
        for idx in combinations(range(4),n):
            base=B[:,idx[0]]
            for active in range(int(allow)+1):
                A=B[:,idx[1:]]-base[:,None]
                if active:
                    A=np.column_stack((A,B[:,4]))
                z=np.linalg.lstsq(A*np.sqrt(w[:,None]),(y-base)*np.sqrt(w),rcond=None)[0]
                co=np.zeros(5)
                co[list(idx)]=[1-z[:n-1].sum(),*z[:n-1]]
                if active:
                    co[4]=z[-1]
                if min(co)<0:
                    continue
                loss=w@((y-B@co)**2)
                if loss<best:
                    best,coeff=loss,co
    gradient=B.T@(w*(y-B@coeff))
    assert np.isclose(sum(coeff[:4]),1)
    assert max(gradient[:4])<=coeff[:4]@gradient[:4]+1e-6
    if allow:
        assert gradient[4]<=1e-6 and abs(coeff[4]*gradient[4])<=1e-6
    print('allow pace',allow,'loss, coefficients, pace derivative',fmt([best,*coeff,-2*gradient[4]]))
    return coeff


if __name__=='__main__':
    data=inputs(sys.argv[1])
    for step in (1,-1):
        cases=episodes(data,step,quiet=True)
        train=[r for r in cases if r.phase=='train' and complete(r)]
        test=[r for r in cases if r.phase=='test']
        predict,current=fit(train)
        print('forward' if step==1 else 'reverse')
        full=design(test,predict,current)
        for allow in (False,True):
            optimize(full,allow)
        if step==1:
            print('first per run')
            first=design([next(s) for _,s in groupby(test,key=lambda r:r.group)],predict,current)
            for allow in (False,True):
                optimize(first,allow)
            print('fit training only')
            y,w,B=full
            for allow in (False,True):
                co=optimize(design(train,predict,current),allow)
                print('transferred closure loss',fmt([w@((y-B@co)**2)]))
