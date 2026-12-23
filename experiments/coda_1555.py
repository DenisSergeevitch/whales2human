"""Transfer a fixed two-step return forecast to six further dates."""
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
            return None
        return i,g[i-3]<g[i-2]<g[i-1]

    for j in range(24,len(y),6):
        q = y[j]
        if q<lo or q>hi or j+6>=len(y):
            flow['extent'] += 1
            continue
        past = h[j-10:j]
        if not w[j]>=100 or not regular(past):
            flow['B'] += 1
            continue
        a,m,b = np.sort(past[:5])[1:4]
        c,n,d = np.sort(past[5:])[1:4]
        left,right = max(a,c),min(b,d)
        if left<=right:
            flow['bands'] += 1
            continue
        source = cue(q)
        if not source:
            flow['A'] += 1
            continue
        if copy_risk(x,y,q):
            flow['copies'] += 1
            continue
        i,real = source
        sham = (cue(q-30*S) or (None,False))[1]
        f = h[j:j+6]
        u,v = np.sort(f[:3])[1],np.sort(f[3:])[1]

        def target(s,t):
            if not regular(f):
                return 3
            if right<s<left and a<=t<=b:
                return 0
            return 1 if a<=s<=b else 2

        own = [w[j], w[j]-w[j-5], np.median(past)/S, past.std()/S,
               (past[-1]-past[0])/S, j+1-y.searchsorted(q-10*S,'right'),
               (h[j-20:j]>3*S//2).sum(), (b-a)/S, (d-c)/S, (m-n)/S,
               (left-right)/S, w[j-5]-w[j-10]]
        shared = [z[i], z[i]-z[i-4], np.median(g[i-4:i])/S, i+1-x.searchsorted(q-20*S),
                  (g[max(0,i-20):i]>3*S//2).sum()]
        if not np.isfinite(own+shared).all():
            flow['missing'] += 1
            continue
        rows.append((tag,j,i,int(real),int(sham),target(u,v),target(v,u),own+shared))
    print('flow',shift,day,tag,*(flow[k] for k in ('extent','B','bands','A','copies','missing')),len(rows))
    return rows


def vote(train,test,k):
    scale = np.array([r[-1][:k] for group in train for r in group]).std(0)
    scale[scale<1e-6] = 1
    features = lambda data: np.array([r[-1][:k] for r in data])/scale
    x = features(test)
    votes = np.zeros((len(x),4),int)
    for data in train:
        tree = cKDTree(features(data))
        dist,idx = tree.query(x,k=13,p=1)
        if np.any(dist[:,11]==dist[:,12]):
            raise ValueError('Ambiguous twelfth vote')
        votes += np.eye(4,dtype=int)[[r[5] for r in data]][idx[:,:12]].sum(1)
    return votes


def evaluate(vb,vs,real,sham,y,alt):
    # Twelve votes per training date, plus a quarter vote for each class.
    b,s = ((v+.25)/(v.sum(axis=1,keepdims=True)+1) for v in (vb,vs))
    move = .05*(np.eye(4)[0]-s)
    a,d = s+move*real[:,None],s+move*sham[:,None]
    def error(p,out=y):
        return ((np.eye(4)[out]-p)**2).sum(1)
    union = real|sham
    return [error(p)[real].mean() for p in (a,s,b)]+[
        (error(d)-error(a))[union].mean(), (error(s,alt)-error(a,alt))[real].mean()]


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


def run(path,shifts,builder,predict,measure):
    streams = load(path)
    train = list(assemble(streams,TRAIN,0,builder).values())
    print('train',*[len(g) for g in train])
    assert min(map(len,train))>12
    for shift in shifts:
        supported = {}
        for day,rows in assemble(streams,TEST,shift,builder).items():
            if not rows:
                print('empty',shift,day)
                continue
            real,sham,y,alt = np.array([r[3:7] for r in rows]).T
            real,sham = real>0,sham>0
            vb,vs = (predict(train,rows,k) for k in (12,17))
            if not shift:
                for r,b,s in zip(rows,vb,vs):
                    print('case',*r[:-1],*b,*s)
            counts = np.bincount(y[real],minlength=4)
            ok = real.sum()>=10 and counts[0]>=3 and real.sum()-counts[0]>=3
            vals = measure(vb,vs,real,sham,y,alt) if real.any() else [np.nan]*5
            if ok:
                supported[day] = vals
            print('day',shift,day,len(rows),real.sum(),*counts,(real|sham).sum(),
                  (real&sham).sum(),int(ok),*(f'{x:.8f}' for x in vals))
        if supported:
            table = np.array(list(supported.values()))
            print('mean',shift,len(table),*(f'{x:.8f}' for x in table.mean(0)))
            if not shift and len(table)>1:
                for i,d in enumerate(supported):
                    gain = np.delete(table[:,1]-table[:,0],i).mean()
                    print('omit',d,f'{gain:.8f}')


if __name__=='__main__':
    run(Path(sys.argv[1]),[0,-1,1,-60,60],trials,vote,evaluate)
