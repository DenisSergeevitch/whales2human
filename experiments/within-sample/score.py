"""Which within-cell schedule wins? Never print individual observations."""
from collections import defaultdict
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import panel
from panel import T
import numpy as np


EPS = 1e-10
ARMS = ('interval','nearest')
LAGS = ('listed','minus16','plus16','minus1sample','plus1sample','minus17','plus17')


def challengers(times,step):
    """Integer picosecond remainders for two rules and all sixteen rotations."""
    n,b = np.divmod(times,step)
    blocks = b.reshape(-1,3,16)
    k = np.arange(16)[:,None]
    index = (np.arange(16)-k)%16
    first = np.take(blocks,index,axis=-1)
    right = blocks >= step//2
    before = np.sum(~right,axis=-1,keepdims=True)
    offset = np.where(right,before,0)
    size = np.where(right,16-before,before)
    order = np.argsort(right,axis=-1,kind='stable')
    rank = np.argsort(order,axis=-1)-offset
    indices = (rank[:,:,None,:]-k)%size[:,:,None,:]+offset[:,:,None,:]
    sorted_offsets = np.take_along_axis(blocks,order,axis=2)
    second = np.take_along_axis(sorted_offsets[:,:,None,:],indices,axis=-1)
    for result in (first,second):
        assert np.all(np.sort(result,axis=-1) == np.sort(blocks,axis=-1)[:,:,None,:])
    assert np.all((second>=step//2) == right[:,:,None,:])
    f = np.stack((first,second)).transpose(0,1,3,2,4).reshape(2,len(n),16,48)
    assert np.all(f[:,:,0] == b)
    gaps = np.diff(n,axis=1)[:,None,:]*step + np.diff(f[:,:,1:],axis=-1)
    assert gaps.min() > 0
    safe = np.all((gaps>=T//4)&(gaps<=3*T//2),axis=-1)
    return n,f,safe


def adjacent(diff,n):
    # diff[j] is centered on sample j+1.
    idx = n[...,None]+np.arange(-3,2)
    if idx.min()<0 or idx.max()+1>=len(diff):
        raise ValueError('Missing bracketing samples')
    pair = [diff[idx+d].reshape(*n.shape,15) for d in (0,1)]
    if not all(np.isfinite(v).all() for v in pair):
        raise ValueError('Nonfinite recording in a scoring window')
    return pair


def unit(x):
    norm = np.linalg.norm(x,axis=-1,keepdims=True)
    return x/np.where(norm==0,1,norm)


def calibrate(diff,times,step):
    def feature(shift):
        cell,phase = np.divmod(times+shift*T,step)
        a,b = adjacent(diff,cell)
        y = a+(b-a)*(phase/step)[...,None]
        return unit(y).mean(axis=1)
    x = feature(0)-(feature(-17)+feature(17))/2
    centered = x-x.mean(axis=0)
    cov = centered.T@centered/len(x)
    cov += np.eye(15)*np.trace(cov)/150
    weight = np.linalg.solve(cov,x.mean(axis=0))
    scale = weight@cov@weight
    if not scale>0:
        raise ValueError('Degenerate calibration')
    return weight/np.sqrt(scale)


def score(diff,weight,n,f,step,shift):
    """Interpolate scalar projections and the quadratic squared norm."""
    move,left = divmod(shift,step)
    cell = n+move
    phase = f+left
    carry = phase>=step
    relative = (phase-carry*step)/step
    a,b = adjacent(diff,cell)
    def coefficients(a,b):
        return (a@weight,b@weight,(a*a).sum(-1),(a*b).sum(-1),(b*b).sum(-1))
    first = coefficients(a,b)
    if left:
        second = coefficients(*adjacent(diff,cell+1))
        p,q,u,v,w = (np.where(carry,y[:,None,:],x[:,None,:]) for x,y in zip(first,second))
    else:
        p,q,u,v,w = (x[:,None,:] for x in first)
    l,r = 1-relative,relative
    norm2 = (u*l+2*v*r)*l+w*r*r
    small = norm2 <= 1e-10*(u+w)
    value = (p*l+q*r)/np.sqrt(np.where(small,1,norm2))
    if small.any():
        i,j,k,t = np.nonzero(small)
        x,y = adjacent(diff,cell[j,t]+carry[small])
        z = x*l[small,None]+y*r[small,None]
        value[small] = unit(z)@weight
    return value.mean(axis=-1)


def compute(record,p,grid):
    n,f,_ = grid
    diff = np.diff(record,2,axis=0)
    weight = calibrate(diff,p.early,p.step)
    delta = []
    for shift in (0,-16*T,16*T,-p.step,p.step,-17*T,17*T):
        scores = score(diff,weight,n,f,p.step,shift)
        delta.append(scores[:,:,:1]-scores[:,:,1:])
    return np.stack(delta,axis=2)


def simulated(p):
    rows = (p.off+50)*T
    noise = np.random.default_rng(281228+p.number).standard_normal(((rows+p.step-1)//p.step,3))
    yield 'noise',noise
    n,r = np.divmod(np.concatenate([p.early,p.late]).ravel(),p.step)
    assert np.min(np.diff(n))>=2
    for name in ('left','nearest','split'):
        data = noise.copy()
        portion = {'left':np.zeros(len(n)),'nearest':(r>=p.step//2).astype(float),
                   'split':r/p.step}[name]
        data[n,0] += 2*(1-portion)
        data[n+1,0] += 2*portion
        yield name,data


def points(delta):
    return (delta>EPS).astype(float)+.5*(abs(delta)<=EPS)


def results(records,arm,show_dates=False):
    """Keep blocks equal even in the optional restricted comparison."""
    wins = np.zeros(len(LAGS),int)
    ties = np.zeros_like(wins)
    total = keep = blocks = 0
    estimates = defaultdict(list)
    for day,delta,safe in records:
        votes = points(delta[arm])
        wins += (votes==1).sum(axis=(0,2))
        ties += (votes==.5).sum(axis=(0,2))
        total += len(votes)*15
        valid = safe[arm]
        count = valid.sum(axis=1)
        keep += count.sum()
        used = count>0
        blocks += used.sum()
        if not used.any():
            raise ValueError('No comparison staying in the interval band')
        within = ((votes*valid[:,None,:]).sum(axis=2)[used]/count[used,None]).mean(axis=0)
        estimates[day].append(np.r_[votes.mean(axis=(0,2)),within[:3]])
    assert sorted(estimates)==list(range(1,10))
    table = np.array([np.mean(estimates[d],axis=0) for d in sorted(estimates)])
    def examine(data):
        true = data[...,0]
        shifted = data[...,1:3].mean(axis=-1)
        return np.stack((true,shifted,true-shifted),axis=-1)
    average = table.mean(axis=0)
    primary = examine(average)
    daily = examine(table)
    omitted = examine((table.sum(axis=0)-table)/8)
    merged = examine(np.vstack((table[:7],table[7:].mean(0))).mean(axis=0))
    positive = sum(daily[:,2]>0)
    success = (primary[0]>=.55 and primary[2]>=.05 and omitted[:,0].min()>=.55 and
               omitted[:,2].min()>=.05 and positive>=7)
    def pct(x):
        return ' '.join(f'{v*100:.5f}' for v in x)
    print('rule',ARMS[arm],'observed shifted lift',pct(primary),'positive',positive,
          'score gate',int(success))
    print('wins',*wins,'ties',*ties,'losses',*(total-wins-ties))
    print('shift percentages',pct(average[:7]))
    print('omit score min max, lift min max',pct([omitted[:,j].min() if i==0 else
          omitted[:,j].max() for j in (0,2) for i in (0,1)]),'merged',pct(merged))
    print('in band',keep,'of',total,'blocks',blocks,'observed shifted lift',pct(examine(average[7:])))
    if show_dates:
        print('date-order observed',pct(daily[:,0]))
        print('date-order shifted',pct(daily[:,1]))
        print('date-order lift',pct(daily[:,2]))
    return primary


def summarize(dataset,folder,label):
    runs = defaultdict(list)
    days = set()
    displacement = np.zeros(2)
    seen = unchanged = moved_nearest = 0
    for p in dataset:
        days.add(p.day)
        grid = challengers(p.late,p.step)
        f = grid[1]
        gaps = abs(f[:,:,1:]-f[:,:,:1])
        displacement += gaps.sum(axis=(1,2,3))/p.step
        seen += gaps[0].size
        unchanged += (gaps==0).sum(axis=(1,2,3))
        moved_nearest += ((f[:,:,1:]>=p.step//2)!=(f[:,:,:1]>=p.step//2)).sum(axis=(1,2,3))
        for kind,data in (panel.readings(p,folder) if folder else simulated(p)):
            delta = compute(data,p,grid)
            runs[kind].append((p.day,delta,grid[2]))
    print(label,'views',len(dataset),'dates',len(days))
    print('click comparisons',seen,'mean absolute shifts in samples',
          *(f'{x/seen:.7f}' for x in displacement))
    print('unchanged',*unchanged,'nearest changed',*moved_nearest)
    print('shift order',*LAGS)
    out = {}
    for kind,records in runs.items():
        print('channel',kind)
        out[kind] = [results(records,arm,folder is not None) for arm in (0,1)]
    if folder is None:
        primary = (abs(out['noise'][0][2])<.05 and abs(out['left'][0][2])<.05 and
                   out['split'][0][0]>=.55 and out['split'][0][2]>=.05)
        stricter = abs(out['nearest'][1][2])<.05
        print('control gates primary stricter',int(primary),int(stricter))


def main():
    args = panel.arguments()
    first,exact = panel.panels(args)
    summarize(first,args.folder,'original segmentation')
    if exact:
        summarize(exact,args.folder,'decimal segmentation')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    main()
