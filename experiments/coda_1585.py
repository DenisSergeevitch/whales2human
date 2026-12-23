"""T-1585. Transfer the T-1550 clock stability forecast to four Atlantic pairs."""
from collections import Counter, defaultdict
from hashlib import file_digest
from itertools import permutations
from pathlib import Path
import sys
import numpy as np

S = 1_000_000_000
LOW, HIGH = S//5, 3*S//2
GROUPS = {  # nominal seconds added to raw detections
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
        indices = starts[1:][np.diff(np.r_[starts,len(t)])[1:]>=5]
        off = GROUPS[tag[:-1]][tag[-1]]*S
        yield tag,(t+off,z,breaks+off,indices)


def latest(x,q):
    j = x.searchsorted(q,side='right')-1
    if j<1 or x[j-1]<q-15*S:
        return np.nan
    return np.log((x[j]-x[j-1])/S)


def bounds(x,q):
    # Use the unshifted A clock. Between successive marks availability
    # can only expire. The gap is constant there, including at the left end.
    left = x.searchsorted(q-S,side='right')-1
    right = x.searchsorted(q+S,side='right')-1
    if left<1:
        return None
    for j in range(left,right+1):
        end = x[j+1] if j<right else q+S
        if end-x[j-1]>15*S:
            return None
    gaps = np.diff(x[left-1:right+1])/S
    return np.log(gaps.min()),np.log(gaps.max())


def sample(data,shift=0):
    rows = []
    for day,group in GROUPS.items():
        for a,b in permutations(group,2):
            x = data[day+a][0]
            y,z,breaks,idx = data[day+b]
            if not day.startswith('17') and shift:
                if a==max(group):
                    x = x+shift*S
                else:
                    y,breaks = y+shift*S,breaks+shift*S
            count = Counter()
            for i in idx:
                q = y[i+4]
                if q-y[0]<60*S or q-x[0]<61*S:
                    count['start']+=1
                    continue
                if not np.isfinite(z[i:i+5]).all():
                    count['depth']+=1
                    continue
                gap = latest(x,q)
                if not np.isfinite(gap):
                    count['A']+=1
                    continue
                if y[-1]<q+30*S:
                    count['tail']+=1
                    continue
                d = np.diff(y[i:i+5])/S
                age = (q-y[i])/S
                feat = [z[i+4],(z[i+4]-z[i])/age,np.median(d),np.ptp(d),age,
                        np.log((y[i]-y[i-1])/S),i+5-y.searchsorted(q-60*S),gap]
                rng = bounds(x,q)
                k = breaks.searchsorted(q)
                event = k<len(breaks) and breaks[k]<=q+30*S
                cell = day,a+b,int(z[i+4]//100),int(age)
                rows.append((day,a+b,q,cell,int(event),feat,rng,latest(x,q-30*S)))
                count['kept']+=1
            print('flow',day,a+b,len(idx),*(count[k] for k in ('start','depth','A','tail','kept')))
    return rows


def fit(train,x,y):
    mu,sd = x[train].mean(0),x[train].std(0)
    scale = np.where(sd>0,sd,1)
    u = (x[train]-mu)/scale
    avg = y[train].mean()
    beta = np.linalg.solve(u.T@u+10*np.eye(u.shape[1]),u.T@(y[train]-avg))
    return lambda v: np.clip(avg+((v-mu)/scale)@beta,0,1)


def score(rows,cases=False):
    train = np.array([r[0].startswith('17') for r in rows])
    x,y = np.array([r[5] for r in rows]),np.array([r[4] for r in rows])
    b = fit(train,x[:,:-1],y)(x[:,:-1])
    model = fit(train,x,y)
    full = model(x)
    delayed = x.copy()
    delayed[:,-1] = [r[7] for r in rows]
    decoy = fit(train & np.isfinite(delayed[:,-1]),delayed,y)(delayed)
    lo,hi = x.copy(),x.copy()
    for i,r in enumerate(rows):
        lo[i,-1],hi[i,-1] = r[6] or (np.nan,np.nan)
    low,high = np.sort([model(lo),model(hi)],axis=0)
    keep = (low>=.5)|(high<.5)
    chosen = np.zeros(len(rows),bool)
    cells = defaultdict(list)
    bydate = defaultdict(list)
    for i,r in enumerate(rows):
        cells[r[3]].append(i)
        bydate[r[0]].append(i)
    for cell,ids in cells.items():
        ranked = sorted(ids,key=lambda i:(-abs(b[i]-.5),rows[i][2]))
        chosen[ranked[:int(keep[ids].sum())]] = True
    print('fit',sum(train),sum(train & np.isfinite(decoy)))
    for i,(d,ab,t,*_) in enumerate(rows):
        if cases and not train[i]:
            print('case',d,ab,t,y[i],int(keep[i]),int(chosen[i]),
                  *[f'{v:.8f}' for v in (low[i],high[i],full[i],b[i],decoy[i])])
    diffs = []
    audit = []
    for d,ii in bydate.items():
        if d.startswith('17'):
            continue
        ids = np.asarray(ii)
        stable,selected = ids[keep[ids]],ids[chosen[ids]]
        common = stable[np.isfinite(decoy[stable])]
        def loss(p,k):
            return np.mean((p[k]-y[k])**2) if len(k) else np.nan
        v = [loss(full,stable),loss(b,selected),loss(b,stable),
             loss(full,common),loss(decoy,common)]
        print('score',d,len(ids),y[ids].sum(),np.isnan(low[ids]).sum(),len(stable),
              len(np.intersect1d(stable,selected)),len(common),*[f'{u:.8f}' for u in v])
        if len(ids)>=20 and 0<sum(y[ids])<len(ids) and len(stable)>=10:
            # Score all nominal cases as a check on selection.
            audit.append([loss(full,ids),loss(b,ids),len(ids)-len(stable)])
            diffs.append([v[0]-v[1],v[0]-v[2],v[3]-v[4]])
    a = np.array(diffs)
    if len(a)>1:
        omit = (a.sum(0)-a)/(len(a)-1)
        print('all',np.mean(audit,0)[:2])
        print('mean',len(a),a.mean(0))
        print('omit',omit.min(0),omit.max(0))


def limits(path):
    from datetime import datetime
    import csv
    pin(path,'6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d')
    any_flag,active = {},{}
    with path.open(newline='') as f:
        for row in csv.DictReader(f):
            tag = row['ind']
            if tag not in ('sw17_182a','sw17_182b','sw17_186a','sw17_186b'):
                continue
            d = tag[2:-1]
            dt = datetime.fromisoformat(row['GMTtime'])-datetime.strptime('20'+d,'%Y_%j')
            stamp = int(dt.total_seconds())*S
            if row['ExposureType'] in ('CAS','MPS','HPS','NS'):
                any_flag[d] = min(stamp,any_flag.get(d,stamp))
                if row['ExposureType']!='NS':
                    active[d] = min(stamp,active.get(d,stamp))
    assert len(active)==len(any_flag)==2
    return any_flag,active


if __name__=='__main__':
    data = dict(tracks(Path(sys.argv[1])))
    early,active = limits(Path(sys.argv[2]))
    print('run nominal')
    rows = sample(data)
    assert sum(r[0].startswith('17') for r in rows)==1165
    score(rows,True)
    for mode,cut in [('protocol',early),('active',active)]:
        print('run',mode,sorted(cut.items()))
        score([r for r in rows if r[0] not in cut or r[2]<cut[r[0]]])
    for shift in (-60,60):
        print('run shift',shift)
        score(sample(data,shift))
