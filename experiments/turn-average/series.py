"""A shared unknown input Gram matrix over a full set of observations."""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import turn_inputs as data
import turn_geometry as geo
from turn_score import by_date, numbers, extremes
import numpy as np
from scipy.optimize import linprog
from scipy.linalg import eigvalsh

PAD=1.e-8


def pairs(H):
    a,b,c=H[:,0,0],H[:,1,1],H[:,0,1]
    d=a*b-c*c
    i,j=np.triu_indices(len(H),k=1)
    mixed=a[i]*b[j]+a[j]*b[i]-2*c[i]*c[j]
    root=np.sqrt(np.maximum(0,mixed*mixed-4*d[i]*d[j]))
    ratio=2*np.minimum(d[i],d[j])/(mixed+root)
    return ratio.min(),ratio[(i%2==0)&(j==i+1)].min()


def width(t):
    return geo.from_cos(np.sqrt(np.clip(t,0.,1.)))


def positive_candidate(H,M):
    # alpha M <= H_i <= beta M gives t=alpha/beta with G=beta M.
    W=np.linalg.inv(np.linalg.cholesky(M))
    e,U=np.linalg.eigh(W@H@W.T)
    k=e[:,0].argmin()
    l=e[:,1].argmax()
    alpha,beta=e[k,0],e[l,1]
    assert np.linalg.eigvalsh(H-alpha*M).min()>=-1e-10
    assert np.linalg.eigvalsh(beta*M-H).min()>=-1e-10
    v=np.stack([U[k,:,0],U[l,:,1]])@W
    return alpha/beta,v/np.linalg.norm(v,axis=1)[:,None]


def upper_bound(H,v,p,q):
    # Valid for any nonnegative weights. Charge all imbalance, including
    # solver tolerance, to the maximum possible trace of the primal M.
    values=np.einsum('ui,vij,uj->uv',v,H,v)
    residue=v.T@((p-q)[:,None]*v)
    cost=max(0.,np.linalg.eigvalsh(residue)[1])*np.trace(H,axis1=1,axis2=2).min()
    scale=p@values.max(axis=1)
    return (q@values.min(axis=1)+cost)/scale if scale>0 else 1.


def solve(H,check=False):
    if np.any(np.linalg.det(H)<=0):
        return 0.,0.,0.,0.,0
    scaling=np.diag(np.diag(np.mean(H,axis=0))**(-.5))
    H=scaling@H@scaling
    pair,adj=pairs(H)
    lo,best=positive_candidate(H,H.mean(axis=0))
    hi=pair
    angle=np.pi*np.arange(64)/64
    v=np.column_stack((np.cos(angle),np.sin(angle)))
    if check:
        weights=np.vstack([eigvalsh(X,H[j]) for j in range(len(H))
                            for X in H[:j]])
        assert abs(min(weights.min(),1/weights.max())-pair)<1.e-8
    for step in range(1,13):
        forms=np.column_stack((v[:,0]**2,2*v[:,0]*v[:,1],v[:,1]**2))
        directional=forms@H[:,[0,0,1],[0,1,1]].T
        top=directional.max(axis=1)
        bot=directional.min(axis=1)
        # -M(v) + t*top(v) <= 0, M(v) <= bot(v).
        matrix=np.vstack((np.column_stack((-forms,top)),
                          np.column_stack((forms,np.zeros(len(v))))))
        rhs=np.r_[np.zeros(len(v)),bot]
        lp=linprog([0.,0.,0.,-1.],A_ub=matrix,b_ub=rhs,bounds=(None,None),
                   method='highs',options={'primal_feasibility_tolerance':1e-9,
                                           'dual_feasibility_tolerance':1e-9})
        if not lp.success:
            raise ValueError(f'No valid solver return, status {lp.status}')
        a,b,c,t=lp.x
        M=np.array([[a,b],[b,c]])
        p,q=np.split(np.maximum(0,-lp.ineqlin.marginals),2)
        hi=min(hi,upper_bound(H,v,p,q))
        if np.linalg.eigvalsh(M).min()<=0:
            # A finite set of directions cannot ensure definiteness.
            z=np.linalg.eigh(M)[1][:,0]
            v=np.vstack((v,z))
            continue
        now,best=positive_candidate(H,M)
        lo=max(lo,now)
        assert lo<=hi+PAD
        if check:
            values=np.stack([eigvalsh(A,M) for A in H])
            assert abs(now-values.min()/values.max())<PAD
            residue=np.einsum('i,ij,ik->jk',p-q,v,v)
            slack=np.trace(H,axis1=1,axis2=2).min()*max(0.,eigvalsh(residue)[1])
            assert now*(top@p)<=bot@q+slack+PAD
        if width(lo-PAD)-width(hi+PAD)<=.001:
            break
        v=np.vstack((v,best))
    return max(0.,lo-PAD),min(1.,hi+PAD),pair,adj,step


def measure(view):
    marks=np.floor(view.rate*view.late).astype(int)
    result=[]
    for k,j in enumerate(marks):
        use=np.column_stack((j,j+1)).ravel()
        assert len(np.unique(use))==96
        X=np.stack((view.a[use],view.m[use]),axis=-1)
        H=X.transpose(0,2,1)@X
        assert np.all(np.isfinite(H))
        lo,hi,pair,adj,step=solve(H,check=(k==0))
        joint=width(hi)
        fields=[width(adj),width(pair),joint,width(lo)]
        if hi<1:
            cosine=abs(H[:,0,1])/np.sqrt(H[:,0,0]*H[:,1,1])
            eta=np.sqrt(2/(1-cosine.max()))*np.array([.001,.005])
            robust=np.where(eta<1,np.sqrt(hi)*(1+eta)/(1-eta),1.)
            fields.extend(geo.from_cos(robust))
        else:
            fields.extend([0.,0.])
        result.append(fields+[step])
    return np.array(result)


def main(args):
    results=[]
    days=[]
    for view in data.views(args,False):
        m=measure(view)
        assert np.all(m[:,0]<=m[:,1]+1e-8)
        gain=m[:,2:4]-m[:,1,None]
        exceed=np.column_stack((gain>.1,gain>.01))
        results.append(np.column_stack((m,exceed)))
        days.append(view.date)
    rows=np.vstack(results)
    interval=rows[:,3]-rows[:,2]
    print('blocks',len(rows),'wide intervals',sum(interval>.001),
          'largest',f'{interval.max():.7f}','max solves',int(rows[:,6].max()))
    print('pooled counts above .1 low/high then .01 low/high',*rows[:,7:].sum(0).astype(int))
    per_view=np.stack([np.median(m[:,:6],axis=0) for m in results])
    print('medians adjacent, all-pair, joint low/high, noise 0.1%, 0.5%')
    extremes('across views',per_view)
    med=by_date(days,per_view)
    rates=by_date(days,np.stack([m[:,7:].mean(0) for m in results]))
    report=np.column_stack((med,rates))
    print('means of view medians then fractions above .1 low/high, .01 low/high')
    extremes('across dates',report)
    print('equal dates',numbers(*report.mean(0)))
    merged=np.vstack((report[:-2],report[-2:].mean(0))).mean(0)
    print('adjacent dates merged, possible majority above .1',bool(merged[7]>.5))
    omissions=np.stack([np.delete(report,k,axis=0).mean(0) for k in range(len(report))])
    print('omissions',len(omissions),'possible majorities above .1',int(sum(omissions[:,7]>.5)))
    extremes('omissions',omissions)


if __name__=='__main__':
    main(data.parse())
