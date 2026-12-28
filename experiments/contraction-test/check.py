"""Re-check fits, the phase sweep and the empirical contrasts on shared inputs."""
import itertools
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import panels as p
import distance as d
import numpy as np


def centred(rows):
    """Split the harmonic into orthogonal even and odd projections."""
    pre=np.arange(-160,0)*.1
    post=np.arange(10,70)*.1
    t=pre-pre.mean()
    w=np.arange(12,36)*(.02*np.pi)
    c=np.cos(w[:,None]*t)
    s=np.sin(w[:,None]*t)
    even=c-c.mean(axis=1,keepdims=True)
    odd=s-np.outer(s@t/(t@t),t)
    dc=even/(even**2).sum(axis=1,keepdims=True)
    ds=odd/(odd**2).sum(axis=1,keepdims=True)
    m=np.stack([r.trace[:160] for r in rows])
    a=m@dc.T
    b=m@ds.T
    energy=(a*a)*(even**2).sum(axis=1)+(b*b)*(odd**2).sum(axis=1)
    f=energy.argmax(axis=1)
    assert all(r.j==j+12 for r,j in zip(rows,f))
    k=np.arange(len(rows))
    z=(a[k,f]-1j*b[k,f])*np.exp(-1j*w[f]*pre.mean())
    trend=m-a[k,f,None]*c[f]-b[k,f,None]*s[f]
    predicted=trend.mean(axis=1,keepdims=True)+np.outer(trend@t/(t@t),post-pre.mean())
    y=np.stack([r.trace[170:] for r in rows])-predicted
    harmonic=np.exp(1j*w[:,None]*(post-pre.mean()))
    cost=.095*np.abs(harmonic.real[:,:,None]*dc[:,None,:]+
                     harmonic.imag[:,:,None]*ds[:,None,:]).sum(axis=2)
    assert np.max(abs(p.ALLOWANCE-cost))<1e-10
    assert np.max(abs(z-[r.z for r in rows]))<1e-10
    assert np.max(abs(y-[r.observed for r in rows]))<1e-10
    return z,y,w[f,None]*post,cost[f]


def sorted_radius(x,y,extra=0.):
    """Sort separately at each sample. y can include a grid dimension."""
    order=x.argsort(axis=0)
    u=np.sort(x,axis=0)
    v=np.take_along_axis(y,order[None,:,:],axis=1)
    def run(a):
        return (a-np.minimum.accumulate(a,axis=1)).max(axis=1)
    return np.maximum(0,(np.maximum(run(v-u),run(-v-u))*.5-extra).max(axis=1))


def groups(rows):
    # Form cells from independently fitted frequencies, verified above.
    for day,rate in sorted({(r.day,r.j) for r in rows}):
        ids=[i for i,r in enumerate(rows) if r.day==day and r.j==rate]
        if len(ids)>=2:
            yield p.LABEL[day],ids


def envelope(x,y,r):
    delta=abs(x[:,None]-x[None,:])
    h=(y[None,:]-r-delta).max(axis=1)
    assert np.max(abs(h-y))<=r+1e-10
    assert np.all(abs(h[:,None]-h[None,:])<=delta+1e-10)


def control():
    x=np.zeros((2,1))
    y=np.array([[-.2],[.2]])
    assert sorted_radius(x,y[None,:,:])[0]==.2
    envelope(x,y,.2)
    # Equal weights and intersecting top edges are included.
    rng=np.random.default_rng(42)
    for n in range(2,10):
        edges=list(itertools.combinations(range(n),2))
        masks=[(1<<a)|(1<<b) for a,b in edges]
        for _ in range(80):
            v=rng.integers(0,6,len(edges))
            goal=max((min(v[i],v[j]) for i,j in itertools.combinations(range(len(v)),2)
                      if len(set(edges[i]+edges[j]))==4),default=0)
            assert d.two_pairs(v,masks)==goal
    print('input tie radius 0.2, envelope and 640 small matching checks passed')


def clean(rows):
    z,_,u,cost=centred(rows)
    grid=np.arange(4096)*(np.pi/2048)
    theta=np.angle(z)
    phase=theta[:,None]+u
    alt=np.zeros((3,6,len(grid)))
    for group,idx in groups(rows):
        turn=np.arcsin(.5*np.sin(grid[:,None]-theta[idx]))
        relative=np.cos(phase[idx][None,:,:]+turn[:,:,None])/1.5
        x=np.cos(phase[idx])
        a=abs(z[idx,None])
        values=sorted_radius(a*x,a*relative)
        adjusted=sorted_radius(a*x,a*relative,cost[idx[0]])
        common=sorted_radius(2*x,2*relative)
        alt[:,group]=np.maximum(alt[:,group],[values,adjusted,common])
    for g,trial in enumerate(d.split(rows)):
        base=trial.curve(grid)
        fixed=trial.curve(grid,True)
        assert np.max(abs(alt[:,g]-[base[:,0],base[:,2],fixed[:,0]]))<1e-9
    for name,v in zip(('ideal','pre-error','two-degree'),alt):
        r=np.partition(v,2,axis=0)[2]
        idx=r.argmin()
        print(name,'grid point',idx,'fourth group',f'{r[idx]:.9f}')
    j=np.partition(alt[0],2,axis=0)[2].argmin()
    for g,idx in groups(rows):
        shift=np.arcsin(.5*np.sin(grid[j]-theta[idx]))
        a=abs(z[idx,None])
        envelope(a*np.cos(phase[idx]),a*np.cos(phase[idx]+shift[:,None])/1.5,
                 alt[0,g,j])
    print('centred and original fits agree to 1e-10, phase curves to 1e-9')
    print('envelope attained in each eligible cell at primary grid witness')


def observed(rows,label):
    z,y,u,_=centred(rows)
    x=abs(z[:,None])*np.cos(np.angle(z)[:,None]+u)
    values=[[] for _ in p.GROUPS]
    for g,idx in groups(rows):
        r=sorted_radius(x[idx],y[None,idx])[0]
        envelope(x[idx],y[idx],r)
        for i,j in itertools.combinations(idx,2):
            values[g].append(max(0,max(abs(y[i]-y[j])-abs(x[i]-x[j]))/2))
    for v,trial in zip(values,d.split(rows)):
        assert np.allclose(sorted(v),np.sort(trial.empirical()),atol=1e-10,rtol=0.)
    radii=sorted([max(v,default=0) for v in values],reverse=True)
    pool=np.array(list(itertools.chain(*values)))
    print(label,len(rows),'windows',np.sum(pool>.19),'of',len(pool),
          'pairs above cutoff, fourth group',f'{radii[3]:.6f}')


if __name__=='__main__':
    control()
    data=p.panels(p.parse(),True)
    clean(data[0])
    keys=set.intersection(*[{(r.day,r.anchor) for r in v} for v in data.values()])
    for lag,rows in data.items():
        observed(rows,f'all lag {lag}')
        observed([r for r in rows if (r.day,r.anchor) in keys],f'common lag {lag}')
