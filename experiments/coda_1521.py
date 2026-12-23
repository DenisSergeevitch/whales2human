"""T-1521. How many regular intervals before a second early detection?"""
from collections import Counter, defaultdict
from hashlib import file_digest
from itertools import permutations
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
        starts = np.maximum.accumulate(np.r_[0,np.where((d<LOW)|(d>HIGH),np.arange(1,len(t)),0)])
        fast = np.flatnonzero(d<LOW)+1
        triggers = fast[fast-starts[fast-1]>=9]
        yield tag,(t+GROUPS[tag[:-1]][tag[-1]]*S,z,starts,fast,triggers)


def sample(data,dt,veto):
    rows = []
    for day,group in GROUPS.items():
        for a,b in permutations(group,2):
            x = data[day+a][0]+dt*S
            t,z,starts,fast,triggers = data[day+b]
            lo,hi = max(t[0],x[0]),min(t[-1],x[-1])
            bouts = np.cumsum(np.r_[False,np.diff(t)>120*S])
            reasons = Counter()
            for i in triggers:
                q = t[i]
                if q-60*S<lo or t[i-9]<lo or q+12*S>hi:
                    reasons['span']+=1
                    continue
                if not np.isfinite([z[i-9],z[i]]).all():
                    reasons['depth']+=1
                    continue
                u,v = np.searchsorted(x,[q-60*S,q+1])
                if v-u<2:
                    reasons['sparse']+=1
                    continue
                tail = t[i-9:i+1]
                ix = np.searchsorted(x,tail-2_000_000)
                if veto and np.any((ix<v)&(x[ix]<=tail+2_000_000)):
                    reasons['copy']+=1
                    continue
                slope = (z[i]-z[i-9])*S/(q-t[i-9])
                recent = np.searchsorted(t[fast],q+1)-np.searchsorted(t[fast],q-60*S)
                vals = [(t[i-1]-t[starts[i-1]])/S,np.median(np.diff(tail[:-1]))/S,
                        (q-t[i-1])/S,z[i],slope,recent,v-u,(q-x[v-1])/S,
                        np.log(np.max(np.diff(x[u:v]))/S)]
                result = 'timeout'
                n = 0
                for k in range(i+1,len(t)):
                    gap = t[k]-t[k-1]
                    if gap>HIGH and t[k-1]+HIGH<=q+12*S:
                        result = 'long'
                        break
                    if t[k]>q+12*S:
                        break
                    if gap<LOW:
                        result = 'short'
                        break
                    n+=1
                reasons['kept']+=1
                rows.append((day,a+b,q,bouts[i],np.sign(slope),result,n,vals))
            print('flow',dt,veto,day,a+b,len(triggers),
                  *(reasons[h] for h in ('span','depth','sparse','copy','kept')))
    return rows


def scores(rows):
    train = np.array([r[0].startswith('17') for r in rows])
    x = np.array([r[-1] for r in rows])
    y = np.array([(np.arange(13)>=r[6]) & (r[5]=='short') for r in rows],float)
    rotated = x.copy()
    blocks = defaultdict(list)
    for i,(d,ab,t,bout,sign,*_) in enumerate(rows):
        blocks[d,ab,bout,sign].append(i)
    for ids in blocks.values():
        rotated[ids,-1] = np.roll(x[ids,-1],len(ids)//2)
    print('rotate',len(rows),len(blocks),sum(len(v)==1 for v in blocks.values()),
          np.sum(rotated[:,-1]==x[:,-1]))
    m = y[train].mean(0)
    loss = []
    for data in (x[:,:0],x[:,:6],x[:,:8],x,rotated):
        mu,sd = data[train].mean(0),data[train].std(0)
        z = (data-mu)/np.where(sd>0,sd,1)
        a = z[train]
        w = np.linalg.solve(a.T@a+10*np.eye(a.shape[1]),a.T@(y[train]-m))
        if data is x:
            print('immediate-coef',w[-1,0])
        p = np.clip(m+z@w,0,1)
        loss.append(np.square(p-y).mean(1))
    return np.array(loss).T


def show(data,dt,veto):
    rows = sample(data,dt,veto)
    loss = scores(rows)
    supported = []
    for day in GROUPS:
        ids = [i for i,r in enumerate(rows) if r[0]==day]
        count = Counter(rows[i][5] for i in ids)
        imm = sum(rows[i][5]=='short' and rows[i][6]==0 for i in ids)
        print('outcomes',dt,veto,day,len(ids),imm,count['short']-imm,count['long'],count['timeout'])
        if day.startswith('17') or not ids:
            continue
        for i in ids:
            d,ab,t,_,_,result,n,_ = rows[i]
            print('case',dt,veto,d,ab,t,result,n,*[f'{z:.8f}' for z in loss[i]])
        m = loss[ids].mean(0)
        print('risk',dt,veto,day,*[f'{v:.8f}' for v in m])
        if len(ids)>=20 and 0<imm<len(ids):
            supported.append(m)
    if supported:
        risk = np.array(supported)
        print('mean',dt,veto,len(risk),*risk.mean(0))
        if len(risk)>1:
            diff = risk[:,3:4]-risk[:,[0,1,2,4]]
            loo = (diff.sum(0)-diff)/(len(diff)-1)
            print('omissions',dt,veto,loo.min(0),loo.max(0))


if __name__=='__main__':
    data = dict(tracks(Path(sys.argv[1])))
    for shift,veto in [(0,0),(0,1),(-1,0),(1,0)]:
        show(data,shift,veto)
