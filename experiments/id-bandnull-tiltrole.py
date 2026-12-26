"""One stereo opener per conservative PCM component. Inputs remain local."""
import csv
from collections import defaultdict, Counter
from decimal import Decimal as D
from itertools import accumulate, combinations
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
import wave
import numpy as np

root = Path(sys.argv[1])
raw = (root/'S19A/retagged.csv').read_bytes()
assert sha256(raw).hexdigest()=='17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
table = dict(enumerate(csv.DictReader(raw.decode('utf-8-sig').splitlines()),2))
rows = {i:r for i,r in table.items() if r['Tag']=='sw061b'}
rec = {i:r['REC'] for i,r in rows.items()}
role = {i:int(D(r['Focal'])) for i,r in rows.items()}
times = {}
for i,r in rows.items():
    gaps = [D(r[f'ICI{k}']) for k in range(1,min(41,int(D(r['nClicks']))))]
    times[i] = list(accumulate(gaps,initial=D(r['TsTo'])))
stream = []
for i,v in times.items():
    for k,t in enumerate(v):
        if k and t<=v[k-1]:
            break
        stream.append((t,i,k))
stream.sort()
suspect = {i for i,v in times.items() if any(b-a<D('.001') for a,b in zip(v[:3],v[1:4]))}
for p,(t,i,k) in enumerate(stream):
    j = p+1
    while j<len(stream) and stream[j][0]-t<=D('.001'):
        _,h,l = stream[j]
        if i!=h:
            if k<4:
                suspect.add(i)
            if l<4:
                suspect.add(h)
        j+=1

manifest = subprocess.check_output(['git','show','134c8a46e:experiments/stereo-caller-label.sha256']).decode()
checks = {x.split()[-1]:x.split()[0] for x in manifest.splitlines() if 'S07/' in x}
files = list(range(1204,1423))
fs = 120000
pcm = {}
for f in files:
    name = f'S07/{f}.wav'
    path = root/name
    assert sha256(path.read_bytes()).hexdigest()==checks[name]
    with wave.open(str(path)) as w:
        assert (w.getframerate(),w.getnchannels(),w.getsampwidth())==(fs,2,2)
        pcm[f] = np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').reshape(-1,2)
order = list(dict.fromkeys(rec.values()))
mapped = sorted(range(2,220),key=lambda i:(order.index(rec[i]),int(D(rows[i]['Whale'])),i))
file = dict(zip(mapped,[f for f in files if f!=1390]))
assert all(abs(len(pcm[f])-(D(rows[i]['Duration'])+1)*fs)<=2 for i,f in file.items())


def matches(subset,n):
    # Every shared n-frame substring contains a complete aligned half-block in
    # the lower-numbered file. Screen by its frame sum, verify all samples.
    step = n//2
    arrays = {f:pcm[f].view('<u4').ravel() for f in subset}
    def rolling(x):
        cs = np.cumsum(np.r_[np.uint64(0),x.astype(np.uint64)])
        return cs[step:]-cs[:-step]
    blocks = defaultdict(list)
    for f,x in arrays.items():
        for p in range(0,len(x)-step+1,step):
            blocks[int(x[p:p+step].sum())].append((f,p))
    index = np.array(sorted(blocks),dtype='uint64')
    pairs = set()
    for g,y in arrays.items():
        k = rolling(y)
        idx = np.minimum(index.searchsorted(k),len(index)-1)
        for q in np.flatnonzero(index[idx]==k):
            for f,p in blocks[int(k[q])]:
                if f>=g or (f,g) in pairs:
                    continue
                x = arrays[f]
                if not np.array_equal(x[p:p+step],y[q:q+step]):
                    continue
                a = min(p,q,step)
                b = min(len(x)-p,len(y)-q,n)
                left = np.flatnonzero(x[p-a:p]!=y[q-a:q])
                right = np.flatnonzero(x[p:p+b]!=y[q:q+b])
                if (a-left[-1]-1 if left.size else a)+(right[0] if right.size else b)>=n:
                    pairs.add((f,g))
    return pairs


group = {f:f for f in files}
links = matches(files,1200)
for i,j in combinations(mapped,2):
    if -len(pcm[file[j]])-600 <= (times[j][0]-times[i][0])*fs <= len(pcm[file[i]])+600:
        links.add((file[i],file[j]))
for f,g in links:
    a,b = sorted((group[f],group[g]))
    group = {k:a if v==b else v for k,v in group.items()}
sizes = Counter(group.values())
records = defaultdict(set)
for i,f in file.items():
    records[group[f]].add(rec[i])


def select(pad):
    # #3161 deployment limits after trimming and clock adjustment.
    safe = defaultdict(list)
    for i,v in times.items():
        duration = D(rows[i]['Duration'])
        if len(v)>=4 and all(x<y for x,y in zip(v[:3],v[1:4])) and duration>=0:
            if 60+3832+pad<=v[0] and max(v[3],v[0]+duration)<=21743-60+3832-pad:
                safe[rec[i]].append(i)
    eligible = {i for g in safe.values() if len({role[j] for j in g})==2 for i in g if i in file}
    assert (len(eligible),len(eligible-suspect))=={5:(99,95),305:(63,60)}[pad]
    keep = {}
    for i in sorted(eligible-suspect,key=lambda i:(times[i][0],i)):
        c = group[file[i]]
        if len(records[c])==1:
            keep.setdefault(c,i)
    shared = {f for pair in matches([file[i] for i in keep.values()],240) for f in pair}
    panel = [i for i in keep.values() if file[i] not in shared]
    print(pad,len(eligible),len(eligible-suspect),len(keep),len(shared),len(panel))
    return panel

panels = {k:select(k) for k in (5,305)}


def lag(x):
    def score(l):
        a,b = x[max(0,l):240+min(0,l),0],x[max(0,-l):240-max(0,l),1]
        den = np.linalg.norm(a)*np.linalg.norm(b)
        return (a@b/den if den else -np.inf,-abs(l),-l)
    return max(range(-120,121),key=score)


def feature(i):
    x = pcm[file[i]].astype(float)
    measures = []
    for k,t in enumerate(times[i][:4]):
        if any((j,h)!=(i,k) and (abs(u-t)<=D('.003') or abs(u-t+D('.010'))<=D('.003'))
               for u,j,h in stream):
            continue
        p = round((t-times[i][0]+D('.5'))*fs)
        pair = np.stack([x[z-120:z+120] for z in [p,p-1200]])
        if np.max(abs(pair))>=32735:
            continue
        pair -= pair.mean(axis=1,keepdims=True)
        power = abs(np.fft.rfft(pair*np.hanning(240)[None,:,None],axis=1))**2
        low,high = power[:,8:25].sum(axis=1),power[:,32:61].sum(axis=1)
        if any(np.any(bg<=0) or np.any(sig<4*bg) for sig,bg in (low,high)):
            continue
        balance = high[0]/low[0]
        delay = lag(pair[0])
        measures.append([10*np.log10(balance[1]/balance[0]),
                         10*np.log10((low[0]+high[0]).sum()),delay,abs(delay)])
    if measures:
        return np.median(measures,axis=0)


features = {i:feature(i) for i in set().union(*panels.values())}
models = dict(tilt=[0],level=[1],lag=[2],absolute=[3],baseline=[1,2,3],plus_tilt=[0,1,2,3])


def auc(train,test,cols):
    x = np.array([features[i][cols] for i in train+test])
    n = len(train)
    sd = x[:n].std(axis=0)
    z = (x-x[:n].mean(axis=0))/np.where(sd==0,1.,sd)
    y = np.array([role[i] for i in train])
    weights = np.linalg.solve(z[:n].T@z[:n]+np.eye(len(cols)),z[:n].T@(y-y.mean()))
    scores = z[n:]@weights+y.mean()
    flags = np.array([role[i] for i in test],dtype=bool)
    diff = scores[flags,None]-scores[~flags]
    return np.mean((diff>0)+0.5*(diff==0))


result = []
for pad,panel in panels.items():
    for method in ('one','singleton'):
        pool = [i for i in panel if method=='one' or sizes[group[file[i]]]==1]
        by = {g:[i for i in pool if rec[i]==g and features[i] is not None]
              for g in sorted({rec[i] for i in panel})}
        mixed = {g for g,v in by.items() if len({role[i] for i in v})==2}
        scores = []
        for g,test in by.items():
            train = [i for h,v in by.items() if h!=g and h in mixed for i in v]
            counts = Counter(role[i] for i in test)
            row = dict(pad=pad,mode=method,REC=g,pre=sum(rec[i]==g for i in pool),
                       n0=counts[0],n1=counts[1],train=len(train),pairs=counts[0]*counts[1])
            row.update(dict.fromkeys(models,''))
            if g in mixed and train:
                assert not {group[file[i]] for i in train}&{group[file[i]] for i in test}
                row.update({name:auc(train,test,col) for name,col in models.items()})
                scores.append([row[k] for k in models])
            result.append(row)
        if scores:
            result.append(dict(pad=pad,mode=method,REC='mean',**dict(zip(models,np.mean(scores,axis=0)))))
            if len(scores)>=3:
                for j,g in enumerate(sorted(mixed)):
                    result.append(dict(pad=pad,mode=method,REC='score_without_'+g,
                                       **dict(zip(models,np.delete(scores,j,axis=0).mean(axis=0)))))
with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
    w = csv.DictWriter(f, fieldnames=result[0],lineterminator='\n')
    w.writeheader()
    w.writerows(result)
