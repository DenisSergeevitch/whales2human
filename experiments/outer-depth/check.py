"""Recheck triple choice, ridge fit, endpoint powers and convex optimum."""
from itertools import combinations,product
from pathlib import Path
import math
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from score import inputs,episodes,matrices,complete,fit,fmt


def alternate(table,end,step):
    # Enumerate all triples independently of depth order, in all minutes.
    options=[]
    for m in set(table):
        if not 1<=m<=end-2:
            continue
        for tri in combinations(sorted(table[m]),3):
            if not all(k in table[m-step] for k in tri):
                continue
            sets=[[table[t][k] for k in tri] for t in (m,m-step)]
            if not all(math.isfinite(r.depth) and r.angle is not None and r.interval>0
                       for rows in sets for r in rows):
                continue
            if len({r.depth for r in sets[0]})!=3:
                continue
            gaps=[]
            for rows in sets:
                a,b,c=sorted(r.angle%3600 for r in rows)
                gaps.extend((b-a,c-b,a+3600-c))
            if min(gaps)>=200:
                options.append((m*step,-min(gaps),tri))
    if options:
        k,_,tri=min(options)
        m=k*step
        return m,tuple(sorted(tri,key=lambda j:table[m][j].depth))


def check(data,step):
    rows=episodes(data,step,quiet=True)
    other=episodes(data,step,quiet=True,method=alternate)
    assert [(r.start,r.now) for r in rows]==[(r.start,r.now) for r in other]
    train=[r for r in rows if r.phase=='train' and complete(r)]
    test=[r for r in rows if r.phase=='test']
    assert min(x.start for x in test)>max(x.start for x in train)
    assert not {x.group for x in test}&{x.group for x in train}
    x,y,w,g=matrices(train)
    xt,yt,wt,gt=matrices(test)

    # Solve an augmented least-squares problem with an intercept column.
    mean=np.average(x,axis=0,weights=w)
    sd=np.sqrt(np.average((x-mean)**2,axis=0,weights=w))
    assert min(sd)>0
    a=np.column_stack((np.ones(len(x)),(x-mean)/sd))
    eye=np.eye(a.shape[1])
    aug=np.vstack((np.sqrt(w[:,None])*a,0.5*eye[1:]))
    targets=np.vstack((np.sqrt(w[:,None])*y,np.zeros((a.shape[1]-1,3))))
    theta=np.linalg.lstsq(aug,targets,rcond=None)[0]
    direct=np.column_stack((np.ones(len(xt)),(xt-mean)/sd))@theta
    change=10*np.clip((yt[:,2]-direct[:,2])/math.log(1.2),-1,1)
    predict,current=fit(train)
    baseline,offset=predict(xt,yt[:,2])
    assert np.allclose(change,2*offset,rtol=1e-10,atol=1e-9)
    assert np.allclose(direct[:,:2],baseline,rtol=1e-10,atol=1e-9)
    shallow=np.array([r.now[0].depth for r in test])
    deep=np.array([r.now[2].depth for r in test])
    assert np.allclose(xt[:,11],deep-shallow)
    yend=np.array([r.after for r in test])
    prior=np.column_stack((shallow,deep))
    valid=np.all(np.isfinite(yend),axis=1)
    assert np.allclose((yend-prior)[valid]*[1,-1],yt[valid,:2])
    base=direct[:,:2].sum(axis=1)
    def gain(endpoint):
        observed=deep-shallow+endpoint[:,0]-endpoint[:,1]
        return (observed-base)**2-(observed-base-change)**2
    vals=gain(yend)
    averages=[np.mean(vals[(gt==i)&valid]) for i in sorted(set(gt[valid]))]
    print('checked choices, training and gain',step,len(rows),fmt([np.mean(averages)]))
    # All completions at both limits of each missing field.
    missing=np.isnan(yend)
    assert missing.sum()<=10
    for radius in (60,1500):
        scores=[]
        for signs in product((-1,1),repeat=missing.sum()):
            filled=yend.copy()
            filled[missing]=np.clip(prior[missing]+radius*np.array(signs),0,1500)
            scores.append(wt@gain(filled))
        print('endpoint corners',radius,len(scores),fmt([min(scores),max(scores)]))

    if step==1:
        # All four control weights are interior. The residual is
        # orthogonal to every control and points away from positive pace.
        observed=(deep-shallow+yend[:,0]-yend[:,1])[valid]
        continuation=np.array([(r.now[0].depth-r.before[0].depth)-
                               (r.now[-1].depth-r.before[-1].depth) for r in test])
        a=np.column_stack((continuation,(deep-shallow)/2,base))[valid]
        g=gt[valid]
        weights=np.array([1/np.sum(g==k) for k in g])
        weights/=weights.sum()
        coef=np.linalg.solve((a.T*weights)@a,(a.T*weights)@observed)
        assert np.all(coef>0) and coef.sum()<1
        errors=observed-a@coef
        deriv=-2*(weights*errors)@change[valid]
        assert np.max(abs(a.T@(weights*errors)))<1e-7 and deriv>9
        print('verified full optimum and derivative',fmt([weights@(errors**2),deriv]))


if __name__=='__main__':
    data=inputs(sys.argv[1])
    for step in (1,-1):
        check(data,step)
