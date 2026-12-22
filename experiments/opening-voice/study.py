"""Reused catalogue and tag clocks. Do not link the two by row number."""
import csv
import sys
from collections import Counter, defaultdict
from math import dist, log
from pathlib import Path
from runpy import run_path
from statistics import fmean

import numpy as np

EXP = Path(__file__).resolve().parents[1]
cat = run_path(str(EXP/'caller-by-type'/'run.py'))
tag = run_path(str(EXP/'onset-order'/'score.py'))
mean, avg = cat['mean'], cat['average']
SEC = tag['MS']*1000


def show(label, values):
    print(label, *(round(v, 6) for v in values))


def features(c):
    for x in (c.gaps[:3], c.gaps[-3:]):
        v = tuple(map(log, x))
        yield v
        yield tuple(a-fmean(v) for a in v)


def classify(old):
    pool = {}
    for k in (7,8,9):
        rows = old[str(k)+'i', k]
        names = cat['roster'](rows)
        pool[k] = [c for c in rows if c.name in names]
    dates = {c.day for rows in pool.values() for c in rows}
    print('dates', len(dates))
    bank = defaultdict(list)
    for k, rows in pool.items():
        for c in rows:
            bank[k, c.name, c.day].append(list(features(c)))
    profiles = {key: avg(v) for key,v in bank.items()}
    bytype = {}
    for k, rows in pool.items():
        daily = defaultdict(lambda: defaultdict(list))
        for c in rows:
            groups = defaultdict(lambda: defaultdict(list))
            for (t,w,d), vector in profiles.items():
                if d != c.day:
                    groups[t][w].append(vector)
            refs = {t:{w:avg(v) for w,v in g.items()} for t,g in groups.items()}
            length = {t:avg(g.values()) for t,g in refs.items()}
            unseen = {t:avg(v for w,v in g.items() if w != c.name) for t,g in refs.items()}
            scores, guesses = [], []
            for truth, candidates in [(k,length),(c.name,refs[k]),(k,unseen)]:
                for j, z in enumerate(features(c)):
                    top = cat['pick']({w:dist(z, v[j]) for w,v in candidates.items()})
                    scores.append((truth in top)/len(top))
                    guesses.append(','.join(map(str,top)))
            daily[c.name][c.day].append(scores+[1/len(refs[k])])
            print('call', c.line, c.day, k, c.name, *guesses)
        bytype[k] = mean(mean(mean(v) for v in days.values()) for days in daily.values())
        show(f'type {k} {len(rows)}', bytype[k])
    show('balanced', mean(bytype.values()))
    for k in pool:
        show('omit '+str(k), mean(v for t,v in bytype.items() if t != k))


def fit(train, test, index, upper):
    def design(rows):
        return np.array([r[2]+r[3][index] for r in rows], float)
    x, y = design(train), np.array([r[1] for r in train])
    scale = x.std(0)
    scale[scale < 1e-10] = 1
    z = (x-x.mean(0))/scale
    beta = np.linalg.solve(z.T@z + 10*np.eye(z.shape[1]), z.T@(y-y.mean()))
    return np.clip(y.mean()+((design(test)-x.mean(0))/scale)@beta, 0, upper)


def evaluate(label, rows, binary=False, details=False):
    losses = []
    days = sorted({r[0] for r in rows})
    for d in days:
        train = [r for r in rows if r[0]!=d]
        test = [r for r in rows if r[0]==d]
        if not train:
            continue
        pred = [fit(train,test,j,1 if binary else 8) for j in range(len(train[0][3]))]
        if label.startswith('shape'):
            # Use the previous test feature in the original chronological order.
            last = {r[4][0]:r[3][1] for r in test}
            swap = []
            for r in test:
                rec = r[4][0]
                swap.append((*r[:3], [[],last[rec]], r[4]))
                last[rec] = r[3][1]
            pred.append(fit(train,swap,1,8))
        observed = np.array([r[1] for r in test])
        losses.append([np.mean(abs(observed-p)**(2 if binary else 1)) for p in pred])
        if details:
            show(f'day {label} {d} {len(test)}',losses[-1])
            for r, values in zip(test,zip(*pred)):
                print('trial',label,*r[4],r[1],*values)
    counts = Counter(r[0] for r in rows)
    show(f'score {label} n={len(rows)} days={len(days)} five={sum(v>=5 for v in counts.values())}',mean(losses))


def prefix(old):
    rows = []
    for (_, n), calls in old.items():
        if n < 4:
            continue
        for c in calls:
            x,z = list(features(c))[:2]
            rows.append((c.day,int(n>=7),[fmean(x)],[[],list(z)],(c.line,)))
    print('long',sum(r[1] for r in rows))
    evaluate('prefix',rows,True,True)


def timing(data, meta, shift):
    shape, role, flow = [], [], Counter()
    for rec, raw in sorted(data.items()):
        events = sorted((x[0]+q,x[-1]+q,i,a,x) for i,(a,x) in raw.items()
                        for q in [shift*(a!=1)])
        starts = Counter(r[0] for r in events)
        wear = [r for r in events if r[3]==1]
        history = []
        for s,t,i,a,x in events:
            typ = meta[i]['guy_coda_type']
            if a==1 or len(x)!=5 or typ not in ('5R1','5R2','5R3','2+3','1+1+3'):
                continue
            prior = [r for r in wear if t-16*SEC<=r[0]<=t]
            future = [r for r in wear if t<r[0]<=t+8*SEC]
            if len(prior)<2 or prior[-1][0]<t-8*SEC:
                flow['history']+=1
            elif prior[-1][0]>=s or any(u<=t<v and b in (1,a) for u,v,j,b,y in events):
                flow['active']+=1
            elif not future:
                flow['censored']+=1
            elif starts[s]>1 or starts[future[0][0]]>1:
                flow['tie']+=1
            else:
                flow['eligible']+=1
                end,_,j,*_ = future[0]
                y = (end-t)/SEC
                recent = [b for u,_,_,b,_ in events if t-8*SEC<=u<=t]
                context = [(t-prior[-1][0])/SEC,(prior[-1][0]-prior[-2][0])/SEC,
                           recent.count(1),len(recent)-recent.count(1),(t-s)/SEC,int(typ=='1+1+3')]
                key = rec,i,j
                same, other = [[r for r in history if r[0]<s and (r[1]==a)==flag]
                               for flag in (True,False)]
                if same and other:
                    role.append((rec[2:5],y,context,[[],[same[-1][2]],[other[-1][2]]],
                                 key+(same[-1][3],other[-1][3])))
                history.append((end,a,y,i))
                refs = [r for r in events if r[1]<s and r[3]==a and len(r[4])==5
                        and meta[r[2]]['guy_coda_type']==typ]
                if refs:
                    _,_,k,_,z = max(refs,key=lambda r:r[1])
                    def ratio(v,b):
                        return log((v[b+2]-v[b+1])/(v[b+1]-v[b]))
                    diff = [abs(ratio(x,b)-ratio(z,b)) for b in (2,0)]
                    shape.append((rec[2:5],y,context,[[],[diff[0]],[diff[1]]],key+(k,)))
    print('flow',shift,flow)
    return shape, role


if __name__ == '__main__':
    root = Path(sys.argv[1])
    _, old, _ = cat['read'](root/'DominicaCodas.csv')
    classify(old)
    prefix(old)
    path = root/'roles.csv'
    data = tag['read'](path,tag['DEV'],retagged=True,collapse_zeros=True)
    with path.open(encoding='utf-8-sig') as f:
        meta = dict(enumerate(csv.DictReader(f),2))
    print('nonwearer IDs',Counter(meta[i]['IDN'] for rec in data.values() for i,(a,x) in rec.items() if a!=1))
    for rec in ('sw061b002_14375','sw085a001_1109','sw085a002_9376'):
        del data[rec]
    for shift in (0,-2*tag['MS'],2*tag['MS']):
        for label, rows in zip(('shape','role'),timing(data,meta,shift)):
            evaluate(label+str(shift),rows,details=not shift)
            if not shift and rows:
                biggest = Counter(r[0] for r in rows).most_common(1)[0][0]
                for omit in [{biggest},{'078','085'}]:
                    evaluate(label+'-omit'+'-'.join(sorted(omit)),[r for r in rows if r[0] not in omit])
