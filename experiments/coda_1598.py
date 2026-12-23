"""Transfer of the interval bend forecast. Input and fold code from T-1555."""
from collections import Counter
from decimal import Decimal
from hashlib import file_digest
from itertools import permutations
from pathlib import Path
import sys

import numpy as np
from scipy.spatial import cKDTree

S = 10**9
PIN = '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'
# Seconds x 100 added to the second recorder. Training offsets from T-1141.
TRAIN = {'sw14_119': ('ab',187017), 'sw15_078': ('bc',124262),
         'sw15_090': ('ab',144972), 'sw15_061': ('bc',383384),
         'sw18_140': ('ab',209346), 'sw19_241': ('ab',423011),
         'sw21_215': ('ab',1357005)}
TEST = {'sw03_197': ('ab',464400), 'sw03_206': ('ac',442300),
        'pm10_222': ('ab',96000), 'pm10_228': ('ab',660000),
        'sw17_182': ('ab',128300), 'sw17_186': ('ab',2190700)}


def load(path):
    with path.open('rb') as f:
        if file_digest(f, 'sha256').hexdigest() != PIN:
            raise ValueError('Wrong clall revision')
    streams = {day+k: {} for day,(names,_) in (TRAIN|TEST).items() for k in names}
    codes = {('"'+tag+'"').encode(): tag for tag in streams}
    total = Counter()
    with path.open('rb') as f:
        next(f)
        for line in f:
            _,sec,k,z = line.split()
            if k in codes:
                tag = codes[k]
                total[tag] += 1
                time = round(Decimal(sec.decode())*S)
                streams[tag].setdefault(time, float(z) if z != b'NA' else np.nan)
    for tag,d in streams.items():
        t = np.array(sorted(d))
        streams[tag] = t,np.array([d[i] for i in t])
        print('input',tag,total[tag],len(t),t[0],t[-1])
    return streams


def copy_risk(x,y,t):
    # Same all-lag window as T-1141.
    u,v = (a[a.searchsorted(t-20*S,'right'):a.searchsorted(t,'right')] for a in (x,y))
    dt = np.subtract.outer(u,v).ravel()
    dt = np.sort(dt[abs(dt)<=3*S])
    peak = max(dt.searchsorted(dt+4_000_000,'right')-np.arange(len(dt)),default=0)
    return peak>=4 and 5*peak>=min(len(u),len(v))


def regular(gaps):
    return min(gaps)>=S//5 and max(gaps)<=3*S//2


def bend(v):
    return (2*sum(v[2:4])-sum(v[:2])-sum(v[4:]))/(4*S)


def trials(A,B,tag,day,shift):
    x,z = A
    y,w = B
    lo,hi = max(x[0],y[0])+60*S,min(x[-1],y[-1])-12*S
    g,h = np.diff(x),np.diff(y)
    flow = Counter()
    rows = []

    def cue(q):
        i = x.searchsorted(q-S,'right')-1
        if i<8 or x[i]<=q-3*S or not z[i]>=100 or not regular(g[i-4:i]):
            return
        first,last = sum(g[i-4:i-2]),sum(g[i-2:i])
        return i,10*abs(last-first)>=first

    for j in range(24,len(y),6):
        t = y[j]
        if not lo<=t<=hi or j+12>=len(y):
            flow['extent']+=1
            continue
        past = h[j-20:j]
        v = past[-6:]
        if not w[j]>=100 or not regular(v) or not bend(v):
            flow['B']+=1
            continue
        now = cue(t)
        if now is None:
            flow['A']+=1
            continue
        if copy_risk(x,y,t):
            flow['copies']+=1
            continue
        i,flag = now
        old = cue(t-30*S)
        prior = int(bool(old and old[1]))
        own = [w[j], w[j]-w[j-5], np.median(past)/S, past.std()/S,
               (past[-1]-past[0])/S, j+1-y.searchsorted(t-10*S,'right'),
               (past>3*S//2).sum(), np.ptp(v)/S, bend(v),
               np.median(v)/S, (v[-1]-v[0])/S]
        shared = [z[i],z[i]-z[i-4],np.median(g[i-8:i-4])/S,i+1-x.searchsorted(t-20*S),
                  (g[max(i-20,0):i]>3*S//2).sum()]
        if not np.isfinite(own+shared).all():
            flow['missing']+=1
            continue
        future = h[j:j+6]
        if not regular(future):
            targets = [3]*4
        elif not np.ptp(v)/2<=np.ptp(future)<=2*np.ptp(v):
            targets = [2]*4
        else:
            targets = [int(bend(v)*bend(future[order])<=0) for order in (
                [0,1,2,3,4,5], [0,2,1,4,3,5], [0,4,1,2,3,5], [0,2,3,4,1,5])]
        rows.append((tag,j,i,int(flag),prior,*targets,t,own+shared))
    print('flow',shift,day,tag,*(flow[k] for k in ('extent','B','A','copies','missing')),len(rows))
    return rows


def vote(train,test,k):
    pooled = np.array([r[-1][:k] for group in train for r in group])
    scale = pooled.std(0)
    scale[scale<1e-6] = 1
    x = np.array([r[-1][:k] for r in test])/scale
    votes = np.zeros((len(x),4),int)
    for group in train:
        ref = np.array([r[-1][:k] for r in group])/scale
        tree = cKDTree(ref)
        dist,idx = tree.query(x,k=13,p=1,workers=2)
        if np.any(dist[:,11]==dist[:,12]):
            raise ValueError('Tie at vote cutoff')
        votes += np.eye(4,dtype=int)[[r[5] for r in group]][idx[:,:12]].sum(1)
    return votes


def measure(vb,vs,y,flags,alt):
    b,s = [(votes+.25)/(1+votes[0].sum()) for votes in (vb,vs)]
    change = .05*(np.eye(4)[0]-s)
    real = flags[0]
    a = s+change*real[:,None]
    def loss(pred,truth):
        return ((pred-np.eye(4)[truth])**2).sum(1)
    primary = [loss(p,y)[real].mean() for p in (a,s,b)]
    disturbed = [(loss(s,k)-loss(a,k))[real].mean() for k in alt]
    decoy = [(loss(s+change*f[:,None],y)-loss(a,y))[real|f].mean() for f in flags[1:]]
    return primary+disturbed+decoy


def assemble(streams,group,shift,builder):
    out = {}
    for day,(pair,delta) in group.items():
        left,right = (day+k for k in pair)
        t,z = streams[right]
        local = {left:streams[left],right:(t+delta*(S//100)+shift*S,z)}
        out[day] = []
        for a,b in permutations(local):
            out[day] += builder(local[a],local[b],b,day,shift)
    return out


def restrict(source,mode):
    # UTC seconds on day of deployment minus origin of left tag.
    cut = {'sw19_241':60180-30764,
           'sw17_182':(89693 if mode=='active' else 80562)-60953,
           'sw17_186':(117172 if mode=='active' else 101679)-61431}
    out = {}
    for d,rows in source.items():
        if mode=='omit' and d in cut:
            continue
        if mode in ('protocol','active') and d in cut:
            rows = [r for r in rows if r[9]<cut[d]*S]
        if mode=='range':
            rows = [r for r in rows if r[5]<2]
        out[d] = rows
    return out


def run(path,build,predict,score,complete=False):
    data = load(path)
    base = assemble(data,TRAIN,0,build)
    at_zero = assemble(data,TEST,0,build)
    scenarios = ['nominal']
    if complete:
        scenarios.extend(['range','protocol','active','omit',-1,1,-60,60])
    for mode in scenarios:
        current = assemble(data,TEST,mode,build) if type(mode)==int else at_zero
        train = list(restrict(base,mode).values())
        print('train',mode,*[len(g) for g in train])
        assert min(map(len,train))>=13
        table = []
        dates = []
        for d,rows in restrict(current,mode).items():
            if not rows:
                print('empty',mode,d)
                continue
            flags,early,y,*alt = np.array([r[3:9] for r in rows]).T
            shifted = []
            for step in (1,-1):
                rot = flags.copy()
                for k in TEST[d][0]:
                    sub = np.array([r[0]==d+k for r in rows])
                    rot[sub] = np.roll(flags[sub],step)
                shifted.append(rot)
            real = flags>0
            controls = [real,early>0,shifted[0]>0,shifted[1]>0]
            counts = np.bincount(y[real],minlength=4)
            supported = real.sum()>=10 and min(counts[0],real.sum()-counts[0])>=3
            # On sensitivity runs only trigger or decoy rows can contribute.
            use = np.ones(len(rows),bool) if mode=='nominal' else np.any(controls,axis=0)
            if not use.any():
                print('empty_flags',mode,d,len(rows))
                continue
            sample = [r for r,v in zip(rows,use) if v]
            votes = [predict(train,sample,k) for k in (11,16)]
            if mode=='nominal':
                for r,f,g,u,v in zip(rows,*shifted,*votes):
                    print('case',*r[:9],f,g,*u,*v)
            loss = score(*votes,y[use],[f[use] for f in controls],[a[use] for a in alt])
            print('day',mode,d,len(rows),int(real.sum()),*counts,int(supported),
                  *(f'{x:.8f}' for x in loss))
            if supported:
                dates.append(d)
                table.append(loss)
        if table:
            result = np.array(table)
            print('mean',mode,len(table),*(f'{x:.8f}' for x in result.mean(0)))
            if len(table)>1:
                for i,d in enumerate(dates):
                    print('omit',mode,d,f'{np.delete(result[:,1]-result[:,0],i).mean():.8f}')


if __name__=='__main__':
    run(Path(sys.argv[1]),trials,vote,measure,True)
