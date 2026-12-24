"""T-1491. Forecast interruptions of the recorded spacing on another tag."""
from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta
from hashlib import file_digest
from itertools import combinations, permutations
from pathlib import Path
import sys
import numpy as np

S = 1_000_000_000
LOW, HIGH = S//5, 3*S//2
GROUPS = {
    '05_199': dict(a=39947,b=45795,c=53832),
    '17_182': dict(a=60953,b=62236),
    '17_186': dict(a=61431,b=83338),
    '19_241': dict(a=30764,b=34994),
    '19_255': dict(b=25901,c=28993),
    '19_259': dict(a=33921,b=37725),
}


def pin(path,digest):
    with path.open('rb') as f:
        if file_digest(f,'sha256').hexdigest()!=digest:
            raise ValueError('Unexpected version of '+path.name)


def availability(path):
    pin(path,'6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d')
    spans = defaultdict(list)
    with path.open() as f:
        for r in csv.DictReader(f):
            t = datetime.fromisoformat(r['GMTtime'])
            spans[r['ind']].extend((t,t+timedelta(seconds=1+float(r['duration']))))
    print('train tags',len(spans))
    for a,b in combinations(sorted(spans),2):
        overlap = min(max(spans[a]),max(spans[b]))-max(min(spans[a]),min(spans[b]))
        if overlap.total_seconds()>0 or a[:-1]==b[:-1]:
            print('span',a,b,overlap.total_seconds())


def tracks(path):
    pin(path,'266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2')
    code = {f'"sw{d}{k}"'.encode():d+k for d,g in GROUPS.items() for k in g}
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


def pair(a,b,delay):
    ta,_,_,ea,indices = a
    tb,z,starts,eb,_ = b
    tb,eb = tb+delay*S,eb+delay*S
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
        da,db = after(ea),after(eb)
        order = 2 if da==db or min(da,db)>30*S else int(da<db)
        x = [(t-lo)/(hi-lo),(t-tb[s])/S,z[j],
             (z[j]-z[j-4])*S/(tb[j]-tb[j-4]),np.median(np.diff(tb[j-4:j+1]))/S,
             (t-tb[j])/S,(t-u)/S,np.median(np.diff(ta[i:i+5]))/S,np.log((u-ta[i-1])/S)]
        rows.append((t,x,[int(db<=30*S),int(da<=30*S),order]))
    return rows,reasons


def sample(data,shift):
    rows = []
    for d,group in GROUPS.items():
        for a,b in permutations(group,2):
            r,c = pair(data[d+a],data[d+b],shift)
            print('flow',shift,d,a+b,len(r),*(c[k] for k in ('span','B','depth')))
            for t,x,y in r:
                rows.append((d,a+b,t,x,y))
    return rows


def losses(rows,endpoint,drop_span=False):
    x = np.array([r[3] for r in rows])
    if drop_span:
        # Added after scoring. Final observed span is unavailable live.
        x[:,0] = 0
    target = np.eye(3 if endpoint==2 else 2)[[r[4][endpoint] for r in rows]]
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


def report(data,shift):
    rows = sample(data,shift)
    for e in ([0,1,2] if shift==0 else [0]):
        vals = losses(rows,e)
        pools = defaultdict(list)
        for i,(d,ab,t,_,y) in enumerate(rows):
            if d.startswith('17'):
                continue
            if e==0:
                print('case',shift,d,ab,t,y[e],*[f'{u:.8f}' for u in vals[i]])
            pools[d].append(i)
            if shift==0:
                pools[d+''.join(sorted(ab))].append(i)
        delta = {}
        for k,ids in sorted(pools.items()):
            y = [rows[i][4][e] for i in ids]
            m = vals[ids].mean(0)
            print('score',shift,e,k,len(y),y.count(1),*[f'{v:.8f}' for v in m])
            if k in GROUPS and len(y)>=20 and len(set(y))>1:
                delta[k] = m[3]-m[2]
        if len(delta)>1:
            leave = [(sum(delta.values())-v)/(len(delta)-1) for v in delta.values()]
            print('mean',shift,e,len(delta),np.mean(list(delta.values())),min(leave),max(leave))
    return rows


if __name__=='__main__':
    availability(Path(sys.argv[1]))
    data = dict(tracks(Path(sys.argv[2])))
    retained = report(data,0)
    for shift in [-1,1,-5,5]:
        report(data,shift)
    risk = losses(retained,0,drop_span=True)
    for day in GROUPS:
        idx = [i for i,r in enumerate(retained) if r[0]==day]
        if idx and not day.startswith('17'):
            print('no_span',day,len(idx),*[f'{v:.8f}' for v in risk[idx].mean(0)])
