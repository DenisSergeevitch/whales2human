"""T-1552. Earlier Atlantic transfer, using the B calculation from T-1525."""
from collections import Counter, defaultdict
from hashlib import file_digest
from itertools import permutations
from pathlib import Path
import sys
import numpy as np

S = 1_000_000_000
LOW, HIGH = S//5, 3*S//2
GROUPS = {  # nominal seconds from an arbitrary reference per date
    '03_197': dict(a=0,b=4644),
    '03_206': dict(a=0,c=4423),
    '10_222': dict(a=0,b=960),
    '10_228': dict(a=0,b=6600),
    '17_182': dict(a=60953,b=62236),
    '17_186': dict(a=61431,b=83338),
}


def pin(path,digest):
    with path.open('rb') as f:
        if file_digest(f,'sha256').hexdigest()!=digest:
            raise ValueError('Unexpected version of '+path.name)


def tracks(path):
    pin(path,'266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2')
    code = {f'"{"pm" if d.startswith("10") else "sw"}{d}{k}"'.encode():d+k for d,g in GROUPS.items() for k in g}
    data = {k:{} for k in code.values()}
    counts = Counter()
    with path.open('rb') as f:
        next(f)
        for line in f:
            _,raw,k,z = line.split()
            if k not in code:
                continue
            tag = code[k]
            v = data[tag]
            counts[tag]+=1
            t = round(float(raw)*S)
            depth = float(z) if z!=b'NA' else np.nan
            v[t] = depth if t not in v or depth==v[t] else np.nan
    for tag,v in data.items():
        t = np.array(sorted(v),dtype=np.int64)
        z = np.array([v[k] for k in t])
        print('source',tag,counts[tag],len(t),int(np.isfinite(z).sum()))
        d = np.diff(t)
        gaps = np.flatnonzero((d<LOW)|(d>HIGH))
        breaks = t[gaps]+np.minimum(d[gaps],HIGH)
        starts = np.r_[0,gaps+1]
        # First five observations of a run following a long gap.
        candidates = starts[1:][(d[gaps]>HIGH)&(np.diff(np.r_[starts,len(t)])[1:]>=5)]
        yield tag,(t+GROUPS[tag[:-1]][tag[-1]]*S,z,starts,
                   breaks+GROUPS[tag[:-1]][tag[-1]]*S,candidates)


def pair(a,b,shift_a,shift_b,veto):
    ta,_,_,_,indices = a
    tb,z,starts,eb,_ = b
    ta = ta+shift_a*S
    tb,eb = tb+shift_b*S,eb+shift_b*S
    lo,hi = max(ta[0],tb[0]),min(ta[-1],tb[-1])
    reasons = Counter()
    rows = []
    for i in indices:
        t,u = ta[i+4],ta[i]
        if ta[i-1]<lo or t+30*S>hi:
            reasons['span']+=1
            continue
        j = np.searchsorted(tb,t,'right')-1
        k = np.searchsorted(tb,u,'right')-1
        s = starts[np.searchsorted(starts,j,'right')-1]
        if k-s<4 or tb[k-4]<lo or t-tb[j]>HIGH:
            reasons['B']+=1
            continue
        if not np.isfinite(z[j-4:j+1]).all():
            reasons['depth']+=1
            continue
        # For a small interval the interruption is observed at its second
        # mark. It cannot already have occurred at decision for eligible B.
        def after(v):
            pos = np.searchsorted(v,t)
            return v[pos]-t if pos<len(v) else 31*S
        if veto:
            marks = ta[i:i+5]
            idx = np.searchsorted(tb,marks-2_000_000)
            if np.any((idx<=j)&(tb[idx]<=marks+2_000_000)):
                reasons['coincident']+=1
                continue
        db = after(eb)
        x = [(t-lo)/(hi-lo),(t-tb[s])/S,z[j],
             (z[j]-z[j-4])*S/(tb[j]-tb[j-4]),np.median(np.diff(tb[j-4:j+1]))/S,
             (t-tb[j])/S,(t-u)/S,np.median(np.diff(ta[i:i+5]))/S,np.log((u-ta[i-1])/S)]
        rows.append((t,x,int(db<=30*S)))
    return rows,reasons


def sample(data,shift,veto):
    rows = []
    for d,group in GROUPS.items():
        for a,b in permutations(group,2):
            # Perturb the second instrument, regardless of its role.
            second = max(group)
            delta = 0 if d.startswith('17') else shift
            r,c = pair(data[d+a],data[d+b],delta*(a==second),delta*(b==second),veto)
            print('flow',shift,veto,d,a+b,len(r),*(c[k] for k in ('span','B','depth','coincident')))
            for t,x,y in r:
                rows.append((d,a+b,t,x,y))
    return rows


def losses(rows,drop_span=False):
    x = np.array([r[3] for r in rows])
    if drop_span:
        # As in the added T-1491 check. Final observed span is unavailable live.
        x[:,0] = 0
    target = np.eye(2)[[r[4] for r in rows]]
    train = np.array([r[0].startswith('17') for r in rows])
    rotated = x.copy()
    idx = defaultdict(list)
    for i,r in enumerate(rows):
        idx[r[:2]].append(i)
    for v in idx.values():
        rotated[v,-1] = np.roll(x[v,-1],len(v)//2)
    scores = []
    for X in (x[:,:0],x[:,:6],x[:,:8],x,rotated):
        mu,sd = X[train].mean(0),X[train].std(0)
        z = (X-mu)/np.where(sd>0,sd,1)
        a = z[train]
        m = target[train].mean(0)
        w = np.linalg.solve(a.T@a+10*np.eye(a.shape[1]),a.T@(target[train]-m))
        p = m+z@w
        cut = (np.sort(p)[:,::-1].cumsum(1)-1)/np.arange(1,p.shape[1]+1)
        p = np.maximum(p-cut.max(1)[:,None],0)
        assert np.allclose(p.sum(1),1)
        scores.append(np.square(target-p).sum(1))
    return np.array(scores).T


def report(data,shift,veto=0):
    rows = sample(data,shift,veto)
    if not (shift or veto):
        assert sum(r[0].startswith('17') for r in rows)==577
    vals = losses(rows)
    shorter = losses(rows,drop_span=True)
    pools = defaultdict(list)
    for i,(d,ab,t,_,y) in enumerate(rows):
        if d.startswith('17'):
            continue
        if not veto:
            print('case',shift,d,ab,t,y,*[f'{u:.8f}' for u in vals[i]])
        pools[d].append(i)
    delta = {}
    for k,ids in sorted(pools.items()):
        y = [rows[i][4] for i in ids]
        m = vals[ids].mean(0)
        print('score',shift,veto,k,len(y),sum(y),*[f'{v:.8f}' for v in m])
        print('no_span',shift,veto,k,*[f'{v:.8f}' for v in shorter[ids].mean(0)])
        if len(y)>=20 and len(set(y))>1:
            delta[k] = m[3]-m[2]
    if len(delta)>1:
        leave = [(sum(delta.values())-v)/(len(delta)-1) for v in delta.values()]
        print('mean',shift,veto,len(delta),np.mean(list(delta.values())),min(leave),max(leave))


if __name__=='__main__':
    data = dict(tracks(Path(sys.argv[1])))
    for shift in [0,-1,1,-5,5,-60,60]:
        report(data,shift)
    report(data,0,1)
