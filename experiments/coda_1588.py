"""T-1588. Choose the A weight before testing. B histories adapted from T-1550."""
from collections import Counter, defaultdict
from hashlib import file_digest
from itertools import permutations
from pathlib import Path
import sys
import numpy as np

S = 1_000_000_000
LOW, HIGH = S//5, 3*S//2
GROUPS = {  # centiseconds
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
                if y[-1]<q+30*S:
                    count['tail']+=1
                    continue
                d = np.diff(y[i:i+5])/S
                age = (q-y[i])/S
                feat = [z[i+4],(z[i+4]-z[i])/age,np.median(d),np.ptp(d),age,
                        np.log((y[i]-y[i-1])/S),i+5-y.searchsorted(q-60*S)]
                def readings(v,lag):
                    return [latest(v,q-lag*S+j*(S//2)) for j in range(-2,3)]
                cues,old = readings(x,2),readings(x,32)
                # Erase later marks as an audit. The production query on the
                # whole sequence must have the same values on the prefix.
                past = x[:x.searchsorted(q-S,side='right')]
                for lag,g in [(2,cues),(32,old)]:
                    assert np.array_equal(g,readings(past,lag),equal_nan=True)
                k = breaks.searchsorted(q)
                event = k<len(breaks) and breaks[k]<=q+30*S
                rows.append((day,a+b,q,feat,int(event),cues,old))
                count['kept']+=1
            print('flow',day,a+b,len(idx),*(count[k] for k in ('start','depth','tail','kept')))
    return rows


def fit(train,x,y):
    mu,sd = x[train].mean(0),x[train].std(0)
    scale = np.where(sd>0,sd,1)
    u = (x[train]-mu)/scale
    avg = y[train].mean()
    beta = np.linalg.solve(u.T@u+10*np.eye(u.shape[1]),u.T@(y[train]-avg))
    return lambda v: np.clip(avg+((v-mu)/scale)@beta,0,1)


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


def run(rows,cut,name):
    day,obs,q,ab = (np.array([r[i] for r in rows]) for i in [0,4,2,1])
    b = np.array([r[3] for r in rows])
    real,old = [np.array([r[i] for r in rows]) for i in (5,6)]
    train = np.array([d.startswith('17') and (d not in cut or u<cut[d])
                      for d,u in zip(day,q)])
    test = np.array([not d.startswith('17') for d in day])
    both = np.isfinite(real).all(1)
    print('fit',name,train.sum(),*[sum(train & np.isfinite(x[:,2])) for x in (real,old)])

    def probabilities(mask,cues):
        base = fit(mask,b,obs)(b)
        design = np.c_[b,cues[:,2]]
        predict = fit(mask & np.isfinite(cues[:,2]),design,obs)
        joint = np.stack([predict(np.c_[b,x]) for x in cues.T],axis=1)
        return base[:,None],np.where(np.isfinite(cues),joint,base[:,None])

    cv = np.empty((len(rows),5,11))
    grid = np.arange(11)/10
    for date in sorted(set(day[train])):
        dev = train & (day==date)
        p,a = probabilities(train & ~dev,real)
        guess = p[:,:,None]+(a-p)[:,:,None]*grid
        cv[dev] = (guess[dev]-obs[dev,None,None])**2
    weights = []
    for flag in (False,True):
        subset = train & (both==flag)
        scores = [cv[subset & (day==d)].mean(0) for d in sorted(set(day[subset]))]
        if scores:
            loss = np.mean(scores,axis=0)
            worst = (loss-loss.min(1,keepdims=True)).max(0)
            i = worst.argmin()
        else:
            i = 0
        print('weight',name,int(flag),subset.sum(),i)
        weights.append(grid[i])
    w = np.array(weights)[both.astype(int),None]
    p,a = probabilities(train,real)
    _,lag = probabilities(train,old)
    mix = p+w*(a-p)
    delayed = p+w*(lag-p)
    pred = p[:,:,None]+(a-p)[:,:,None]*grid
    err = (np.concatenate([pred,mix[:,:,None],delayed[:,:,None]],axis=2)
           -obs[:,None,None])**2
    for i in np.flatnonzero(test):
        print('case',name,day[i],ab[i],q[i],obs[i],int(both[i]),
              *[f'{v:.7f}' for v in (p[i,0],*a[i],*mix[i],*delayed[i])])
    def show(key,loss):
        regret = (loss-loss[:,:11].min(1,keepdims=True)).max(0)
        ix = [11,0,5,10,12]
        print('loss',name,key,*[f'{v:.8f}' for v in np.r_[loss[2,ix],regret[ix]]])
    # Added after scoring. Keep availability and training rows but discard
    # the value of the A interval in each model.
    if name=='full':
        for tag,g,original in [('near',real,mix),('older',old,delayed)]:
            sel = train & np.isfinite(g[:,2])
            restricted = fit(sel,b,obs)(b)
            alt = np.where(np.isfinite(g),restricted[:,None],p)
            masked = p+w*(alt-p)
            table = []
            for d in sorted(set(day[test])):
                k = day==d
                diff = ((original[k]-obs[k,None])**2-(masked[k]-obs[k,None])**2).mean(0)
                table.append(diff)
                print('masked',tag,d,*[f'{z:.8f}' for z in diff])
            print('masked',tag,'all',*[f'{z:.8f}' for z in np.mean(table,axis=0)])
    scores = {}
    for d in sorted(set(day[test])):
        k = day==d
        pos = obs[k].sum()
        print('n',name,d,k.sum(),pos,both[k].sum(),np.isnan(real[k,2]).sum())
        if k.sum()>=20 and 0<pos<k.sum():
            scores[d] = err[k].mean(0)
            show(d,scores[d])
    show('all',np.mean(list(scores.values()),axis=0))
    for d in scores:
        show('omit-'+d,np.mean([x for k,x in scores.items() if k!=d],axis=0))


if __name__=='__main__':
    data = dict(tracks(Path(sys.argv[1])))
    early,active = limits(Path(sys.argv[2]))
    rows = sample(data)
    for cut,name in [({},'full'),(early,'early'),(active,'active')]:
        run(rows,cut,name)
