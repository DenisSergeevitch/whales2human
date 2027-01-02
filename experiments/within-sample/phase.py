"""All within-side permutations and every constant clock phase per view."""
from collections import defaultdict
from itertools import permutations
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import panel
import score
import verify
import numpy as np


T = panel.T
WIDTH = 14


def retained(p):
    cells,phase = np.divmod(p.late.reshape(-1,3,16),p.step)
    lo,hi = phase.copy(),phase.copy()
    lo[...,1:-1] = phase[...,1:-1].min(axis=-1,keepdims=True)
    hi[...,1:-1] = phase[...,1:-1].max(axis=-1,keepdims=True)
    steps = np.diff(cells,axis=-1)*p.step
    minimum = steps+lo[...,1:]-hi[...,:-1]
    maximum = steps+hi[...,1:]-lo[...,:-1]
    good = np.all((minimum>=T//4+1000)&(maximum<=3*T//2-1000),axis=(1,2))
    if not good.any():
        raise ValueError('No fully supported block in a view')
    return tuple(values[good,:,1:-1].reshape(-1,WIDTH) for values in (cells,phase))


def matrices(p,record,cells,fraction):
    diff = np.diff(record,2,axis=0)
    weight = score.calibrate(diff,p.early,p.step)
    total = np.zeros((*cells.shape,WIDTH))
    for delta,factor in ((0,1),(-16,-.5),(16,-.5)):
        assert (delta*T)%p.step == 0
        a,b = score.adjacent(diff,cells+delta*T//p.step)
        for start in range(0,len(cells),64):
            block = slice(start,start+64)
            f = fraction[block,None,:,None]/p.step
            vector = (1-f)*a[block,:,None,:]+f*b[block,:,None,:]
            total[block] += factor*(score.unit(vector)@weight)
    # Independent interpolation on every cell and fraction of four sections.
    other = record[:-2]+record[2:]-2*record[1:-1]
    w = verify.weight(other,p)
    positions = cells[:4,:,None]*p.step+fraction[:4,None,:]
    check = np.zeros_like(positions,dtype=float)
    for lag,h in ((0,1),(16,-.5),(-16,-.5)):
        check += h*(verify.vectors(other,positions[...,None]+lag*T,p.step)@w)
    assert np.max(abs(check-total[:4])) < 1e-7
    return total


def moments(c):
    """Mean excess and variance of a sum over a uniform permutation."""
    n = c.shape[-1]
    if n<2:
        return np.zeros((2,len(c)))
    row = c.mean(axis=-1,keepdims=True)
    col = c.mean(axis=-2,keepdims=True)
    centered = c-row-col+row.mean(axis=-2,keepdims=True)
    return np.array([np.trace(centered,axis1=-2,axis2=-1),
                     np.sum(centered**2,axis=(-1,-2))/(n-1)])


def brute(c):
    n = len(c)
    totals = [sum(c[i,j] for i,j in enumerate(path)) for path in permutations(range(n))]
    return np.trace(c)-np.mean(totals),np.var(totals)


def synthetic():
    r = np.random.default_rng(4282)
    comparisons = 0
    for n in range(8):
        for case in range(7):
            c = r.integers(-5,6,size=(n,n)).astype(float)
            if n>1 and case%2:
                c[:,0] = c[:,1]
            assert np.allclose(moments(c[None])[:,0],brute(c),rtol=0,atol=1e-11)
            comparisons += 1
    print('permutation moment checks',comparisons)


def sweep(c,phase,step):
    """Sort in both dimensions, then update each view only at tied phase events."""
    order = np.argsort(phase,axis=1,kind='stable')
    row = np.arange(len(c))
    f = phase[row[:,None],order]
    z = c[row[:,None,None],order[:,:,None],order[:,None,:]]
    by_rank = np.stack([moments(z[:,:k,:k])+moments(z[:,k:,k:])
                        for k in range(WIDTH+1)],axis=-1)
    jumps = np.diff(by_rank,axis=-1).reshape(2,-1)
    keys = f.ravel()+1
    index = np.argsort(keys,kind='stable')
    levels,first = np.unique(keys[index],return_index=True)
    change = np.add.reduceat(jumps[:,index],first,axis=1)
    totals = np.column_stack((by_rank[:,:,0].sum(axis=1),change)).cumsum(axis=1)
    visits = np.r_[0,levels]
    worst,best = np.argmin(totals[0]),np.argmax(totals[0])
    def at(k):
        return np.searchsorted(visits,k,side='right')-1
    for tick in (0,step*37//100,step//2,step,visits[worst],visits[best]):
        cut = (f<tick).sum(axis=1)
        direct = by_rank[:,row,cut].sum(axis=1)
        assert np.allclose(direct,totals[:,at(tick)],rtol=1e-10,atol=1e-8)
    valid = np.column_stack((np.ones(len(c),bool),f[:,1:]!=f[:,:-1],np.ones(len(c),bool)))
    unrestricted = np.where(valid,by_rank[0],np.inf).min(axis=1).sum()
    assert unrestricted <= totals[0,worst]+1e-8
    scale = c.shape[0]*WIDTH
    means = [totals[0,i] for i in (0,at(step*37//100),at(step//2),worst,best)]
    return np.r_[np.array(means+[unrestricted])/scale,totals[1].max()/scale**2]


def extra(p):
    yield from score.simulated(p)
    rows = ((p.off+50)*T+p.step-1)//p.step
    data = np.random.default_rng(281228+p.number).standard_normal((rows,3))
    n,r = np.divmod(np.concatenate([p.early,p.late]).ravel(),p.step)
    data[n+(100*r>=37*p.step),0] += 2
    yield 'other37',data


def report(label,days,real):
    scores,variances = [],[]
    for day in sorted(days):
        values = np.array(days[day])
        scores.append(values[:,:-1].mean(axis=0))
        variances.append(values[:,-1].sum()/len(values)**2)
    scores = np.asarray(scores)
    means = scores.mean(axis=0)
    var = sum(variances)/len(days)**2
    lower = means[3]
    tail = var/(var+lower**2) if lower>0 else 1.0
    worst = scores[:,3]
    deleted = (worst.sum()-worst)/(len(days)-1)
    print(label,'means',*(f'{x:.7f}' for x in means))
    print('positive dates',sum(worst>0),'omit min max',f'{deleted.min():.7f}',f'{deleted.max():.7f}',
          'max reference sd',f'{np.sqrt(var):.7f}','Cantelli',f'{tail:.7f}')
    if real:
        print('date-order minima',*(f'{x:.7f}' for x in worst))


def main():
    args = panel.arguments()
    synthetic()
    data,_ = panel.panels(args)
    totals = defaultdict(lambda:defaultdict(list))
    kept = []
    for p in data:
        cells,phase = retained(p)
        kept.append(len(cells)//3)
        for name,signal in (panel.readings(p,args.folder) if args.folder else extra(p)):
            c = matrices(p,signal,cells,phase)
            totals[name][p.day].append(sweep(c,phase,p.step))
    print('late blocks',sum(kept),'view range',min(kept),max(kept),
          'movable positions',sum(kept)*42)
    print('order theta 0, 0.37, 0.5, view minimum, view maximum, section minimum')
    for key,days in totals.items():
        report(key,days,args.folder is not None)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    main()
