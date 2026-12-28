"""Screen fitted frequencies against a bounded input error in both models."""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import panels as p
import distance as d
import check
import numpy as np

ERR=.095
N=len(p.PRE)
TOL=1e-8


def lower(D,v,norm):
    a=D@v
    return v@a-2*ERR*abs(a).sum()-N*ERR**2*norm


def screen(rows):
    """Direct quadratic forms using orthogonal projectors."""
    proj=p.PRIOR_DESIGN@p.PSEUDO
    line=p.PRIOR_DESIGN[0,:,:2]
    null=np.eye(N)-line@np.linalg.pinv(line)
    B=ERR*np.sqrt(N)*np.linalg.norm(p.PSEUDO[:,2:,:],ord=2,axis=(1,2))
    norms=np.zeros((24,24))
    for i in range(len(proj)):
        for j in range(i):
            norms[i,j]=norms[j,i]=max(abs(np.linalg.eigvalsh(proj[i]-proj[j])))
    limits=[]
    for r in rows:
        j=r.j-12
        x=r.trace[:N]
        margins=[lower(proj[j]-m,x,norms[j,k]) for k,m in enumerate(proj) if k!=j]
        improve=lower(.8*null+proj[j]-np.eye(N),x,.2)
        limits.append((min(margins),improve,abs(r.z)-B[j]-1))
    return np.array(limits),B


def alternate(rows):
    """Centered trigonometric basis, principal angles and residual energies."""
    t=(np.arange(N)-(N-1)/2)*.1
    w=np.pi*p.GRID[:,None]/50
    c=np.cos(w*t)
    s=np.sin(w*t)
    even=c-c.mean(axis=1,keepdims=True)
    odd=s-np.outer(s@t/(t@t),t)
    even_mag=np.linalg.norm(even,axis=1)
    odd_mag=np.linalg.norm(odd,axis=1)
    u=even/even_mag[:,None]
    v=odd/odd_mag[:,None]
    B=ERR*np.sqrt(N)/np.minimum(even_mag,odd_mag)
    # Odd and even components remain perpendicular across frequencies.
    spread=np.sqrt(np.maximum(0,1-np.minimum((u@u.T)**2,(v@v.T)**2)))
    alternate_limits=[]
    for r in rows:
        j=r.j-12
        x=r.trace[:N]
        residual=x-x.mean()-t*(x@t)/(t@t)
        a,b=u@residual,v@residual
        fit=u*a[:,None]+v*b[:,None]
        energy=a*a+b*b
        cost=2*ERR*abs(fit-fit[j]).sum(axis=1)+N*ERR**2*spread[j]
        margins=np.delete(energy[j]-energy-cost,j)
        improve=(energy[j]-.2*(residual@residual)
                 -2*ERR*abs(fit[j]-.2*residual).sum()-.2*N*ERR**2)
        mag=np.hypot(a[j]/even_mag[j],b[j]/odd_mag[j])
        alternate_limits.append((min(margins),improve,mag-B[j]-1))
    return np.array(alternate_limits),B


def verify(rows,B,angles,raw):
    z,_,u,cost=check.centred(rows)
    theta=np.angle(z)
    h=theta[:,None]+u
    groups=np.zeros((6,len(angles)))
    for group,idx in check.groups(rows):
        shift=np.arcsin(.5*np.sin(angles[:,None]-theta[idx]))
        a=abs(z[idx,None])
        x=a*np.cos(h[idx])
        y=a*np.cos(h[idx][None,:,:]+shift[:,:,None])/1.5
        extra=cost[idx[0]]+B[rows[idx[0]].j-12]
        scores=check.sorted_radius(x,y,extra)
        groups[group]=np.maximum(groups[group],scores)
    assert np.max(abs(groups-raw[:,:,3]))<1e-9
    print('two-sided curves matched sorted-input calculation to 1e-9')


def trial(rows,B):
    tests=d.split(rows)
    groups=sum(bool(g.edges) for g in tests)
    if groups<4:
        print('inconclusive, fewer than four groups with a pair')
        return
    amp=max(abs(r.z) for r in rows)
    print('groups supported',groups,'max amplitude',f'{amp:.8f}')
    for n in (4096,8192,16384,32768,65536):
        angles=(2*np.pi/n)*np.arange(n)
        raw=np.array([t.curve(angles,prior_bound=B) for t in tests])
        two=raw[:,:,3]
        scores={'original':d.fourth(raw[:,:,0]),'alternative':d.fourth(raw[:,:,2]),
                'both':d.fourth(two)}
        for i in range(6):
            scores['both omit '+str(i+1)]=d.fourth(np.delete(two,i,axis=0))
        out={name:d.bounds(v,amp*np.pi/(3*n)) for name,v in scores.items()}
        if all(r[-1]!='unresolved' for r in out.values()) or n==65536:
            break
    print('grid',n,'fourth group, grid index starting at zero, lower, upper')
    for name,(i,lo,hi,status) in out.items():
        decision='certified' if status=='above' else 'no guarantee'
        print(name,i,f'{lo:.9f}',f'{hi:.9f}',decision)
    print('two-sided group minima and group scores at grid witness')
    for g,v in enumerate(two):
        print(g+1,f'{v.min():.7f}',f'{v[out["both"][0]]:.7f}')
    verify(rows,B,angles,raw)


def main(args):
    rows=p.panels(args,True)[0]
    limits,B=screen(rows)
    other,b=alternate(rows)
    assert np.max(abs(B-b))<1e-10
    assert np.max(abs(limits-other))<1e-8
    assert np.array_equal(limits>TOL,other>TOL)
    print('two screens agree for all windows, margins within 1e-8')
    print('coefficient bound across frequencies',f'{B.min():.8f}',f'{B.max():.8f}')
    good=np.ones(len(rows),dtype=bool)
    for k,label in enumerate(('frequency','improvement','amplitude')):
        good&=limits[:,k]>TOL
        print(label,good.sum())
    retained=[r for r,g in zip(rows,good) if g]
    d.report_support(retained)
    print('group windows cells singletons pairs')
    for i,t in enumerate(d.split(retained)):
        print(i+1,*d.supports(t.rows))
    trial(retained,B)


if __name__=='__main__':
    main(p.parse())
