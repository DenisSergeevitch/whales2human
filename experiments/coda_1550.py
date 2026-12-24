"""T-1550. Can B abstain when uncertainty in the A clock could reverse a forecast?"""
from collections import Counter, defaultdict
from hashlib import file_digest
from itertools import permutations
from pathlib import Path
import sys
import numpy as np

S = 1_000_000_000
LOW, HIGH = S//5, 3*S//2
GROUPS = {  # centiseconds
    '05_199': dict(a=3994700,b=4579500,c=5383200),
    '19_241': dict(a=3076400,b=3499400),
    '19_255': dict(b=2590100,c=2899300),
    '19_259': dict(a=3392100,b=3772500),
    '14_119': dict(a=0,b=187017),
    '15_061': dict(b=0,c=383384),
    '15_090': dict(a=0,b=144972),
    '17_182': dict(a=6095300,b=6223600),
    '17_186': dict(a=6143100,b=8333800),
    '18_140': dict(a=0,b=209346),
    '21_215': dict(a=0,b=1357005),
}


def pin(path,digest):
    with path.open('rb') as f:
        if file_digest(f,'sha256').hexdigest()!=digest:
            raise ValueError('Unexpected version of '+path.name)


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
        indices = starts[1:][np.diff(np.r_[starts,len(t)])[1:]>=5]
        off = GROUPS[tag[:-1]][tag[-1]]*(S//100)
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


def sample(data):
    rows = []
    for day,group in GROUPS.items():
        for a,b in permutations(group,2):
            x = data[day+a][0]
            y,z,breaks,idx = data[day+b]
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


def score(rows):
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
        if not train[i]:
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
            # After scoring, isolate the effect of abstaining. Score both
            # models over all nominal rows and B on the rejected subset.
            audit.append([loss(full,ids),loss(b,ids),loss(b,ids[~keep[ids]])])
            diffs.append([v[0]-v[1],v[0]-v[2],v[3]-v[4]])
    a = np.array(diffs)
    if len(a)>1:
        omit = (a.sum(0)-a)/(len(a)-1)
        print('added-all',np.nanmean(audit,0))
        print('mean',len(a),a.mean(0))
        print('omit',omit.min(0),omit.max(0))


if __name__=='__main__':
    score(sample(dict(tracks(Path(sys.argv[1])))))
