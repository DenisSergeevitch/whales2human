"""Separate catalogue, REC and regression reconstruction. Also runs later checks."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from math import log, dist
from pathlib import Path
from statistics import mean

import numpy as np

root = Path(sys.argv[1])
out = [line.split() for line in Path(sys.argv[2]).read_text().splitlines()]
tags = '106a 114b 119b 061b 078a 085a 090a'.split()


def read(file, key):
    path = root/file
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    manifest = Path(__file__).resolve().parents[1]/'inputs.sha256'
    assert any(row.split()==[digest,key] for row in manifest.read_text().splitlines())
    with path.open(encoding='utf-8-sig') as f:
        yield from enumerate(csv.DictReader(f), 2)


def gaps(r):
    return tuple(D(r[f'ICI{k}']) for k in range(1,int(r['nClicks'])))


def centered(x):
    z = list(map(log,x))
    return np.array(z)-mean(z)


def sharp(name, items):
    counts = Counter()
    for x in items:
        if len(x)>=3 and min(x[:2])>=D('.220') and D('.015')<=x[2]<D('.160'):
            counts[6*x[2]<x[0]+x[1], len(x)>=6] += 1
    print(name,counts)


copies, data = Counter(), {}
for i,r in read('DominicaCodas.csv','S01/DominicaCodas.csv'):
    if not 2005 <= int(r['Date'][-4:]) <= 2010:
        continue
    d,w,x = r['Date'],r['IDN'],gaps(r)
    copies[d,x] += 1
    if (len(w)==4 and w.isdigit() and 0<int(w)<9999 and len(r['Unit'])==1 and
            r['CodaType'] and 'NOISE' not in r['CodaType'] and 3<=len(x)<=9 and min(x)>0):
        data[i] = d,w,x,r['CodaType']
data = {i:r for i,r in data.items() if copies[r[0],r[2]]==1}
sharp('historical', [r[2] for r in data.values()])
sharp('dialogues',[gaps(r) for _,r in read('dialogues.csv','S01/sperm-whale-dialogues.csv')
                   if r['REC'][2:6] in tags])
prefix, bank = {}, defaultdict(lambda: defaultdict(list))
for i,(d,w,x,t) in data.items():
    n = len(x)+1
    if n>=4:
        prefix[i] = d,int(n>=7),[mean(map(log,x[:3]))], [list(centered(x[:3]))]
    if n in (7,8,9) and t==str(n)+'i':
        bank[n,w][d].append(i)
bank = {k:v for k,v in bank.items() if len(v)>=2}
calls = {i:v for (n,w),days in bank.items() for d,ids in days.items() for i in ids
         for v in [(n,w,d)]}
assert set(calls)=={int(r[1]) for r in out if r[0]=='call'}
trial = {int(r[1]):r for r in out if r[0]=='call'}
scores = defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
for i,(n,w,d) in calls.items():
    hits = []
    predictions = []
    for pos in [slice(0,3),slice(-3,None)]:
        raw = {j:np.log(np.array(data[j][2][pos],float)) for j in calls}
        shape = {j:z-z.mean() for j,z in raw.items()}
        for attr,truth in [(raw,n),(shape,w)]:
            profiles, nearest = defaultdict(list), defaultdict(list)
            for (m,u), dates in bank.items():
                if attr is shape and m!=n:
                    continue
                label = m if attr is raw else u
                means = []
                for day,ix in dates.items():
                    if day!=d:
                        means.append(np.mean([attr[j] for j in ix],axis=0))
                        nearest[label].extend(dist(attr[j],attr[i]) for j in ix)
                profiles[label].append(np.mean(means,axis=0))
            for costs in ({k:dist(attr[i],np.mean(v,axis=0)) for k,v in profiles.items()},
                          {k:min(v) for k,v in nearest.items()}):
                best = [k for k,v in costs.items() if v-min(costs.values())<=1e-10]
                hits.append((truth in best)/len(best))
                predictions.append(str(best[0]))
    assert predictions[::2]==[trial[i][k] for k in (5,10,7,12)]
    scores[n][w][d].append(hits)
    print('nearest',i,*predictions[1::2])
print('joint opening count and closing ID',sum(v[0] and v[6] for t in scores.values()
      for w in t.values() for day in w.values() for v in day))
print('catalogue',np.mean([np.mean([np.mean([np.mean(v,axis=0) for v in day.values()],axis=0)
      for day in group.values()],axis=0) for group in scores.values()],axis=0))


def fit(rows, test, col, bound):
    def matrix(keys):
        return np.array([[1]+rows[i][2]+(rows[i][3][col-1] if col else []) for i in keys],float)
    train = list(set(rows)-set(test))
    x,z = matrix(train),matrix(test)
    sd = x[:,1:].std(0)
    sd[sd<1e-10]=1
    x[:,1:] /= sd
    z[:,1:] /= sd
    penalty = np.eye(x.shape[1])*np.sqrt(10)
    penalty[0,0]=0
    y = [rows[i][1] for i in train]
    b = np.linalg.lstsq(np.vstack((x,penalty)),np.r_[y,np.zeros(len(penalty))],rcond=None)[0]
    return np.clip(z@b,0,bound)


def recount(rows, label, width, bound, external=False):
    if not rows:
        print(label,'empty')
        return
    losses = []
    if not external:
        lines = {int(r[2 if bound==1 else 3]):r for r in out if r[:2]==['trial',label]}
        assert lines.keys()==rows.keys(),label
    for d in sorted({v[0] for v in rows.values()}):
        if d=='103' or not any(v[0]!=d for v in rows.values()):
            continue
        test = [i for i,r in rows.items() if r[0]==d]
        y = np.array([rows[i][1] for i in test])
        pred = np.array([fit(rows,test,j,bound) for j in range(width)])
        if not external:
            for i in test:
                where = 3 if bound==1 else (6 if label=='shape0' else 7)
                assert abs(float(lines[i][where])-rows[i][1])<1e-8
                if bound!=1:
                    assert rows[i][4]==list(map(int,lines[i][4:where]))
            np.testing.assert_allclose(pred.T,[[float(t) for t in lines[i][where+1:where+1+width]]
                                              for i in test],atol=1e-7,rtol=0)
        losses.append(np.mean(abs(pred-y)**(2 if bound==1 else 1),axis=1))
    print(label,Counter(r[0] for r in rows.values()),np.mean(losses,axis=0) if losses else None)


recount(prefix,'prefix',2,1)
recs = defaultdict(list)
for i,r in read('roles.csv','S19A/dswp-2014-2016-retagged-maor-2025.csv'):
    rec = r['REC']
    if rec[2:6] not in tags+['103a'] or rec in ('sw061b002_14375','sw085a001_1109','sw085a002_9376'):
        continue
    x = tuple(a for a in gaps(r) if a>0)
    s = D(r['TsTo'])
    recs[rec].append((s,s+sum(x),i,int(r['Whale']),r['guy_coda_type'],x))

shapes, roles, longer, later = {},{},{},{}
for rec,events in recs.items():
    day = rec[2:5]
    B = sorted(r for r in events if r[3]==1)
    starts = Counter(r[0] for r in events)
    past = []
    for s,t,i,a,k,x in sorted(events):
        five = len(x)==4 and k in ('5R1','5R2','5R3','1+1+3','2+3')
        if a==1 or starts[s]>1 or not (five or 6<=len(x)<=8):
            continue
        before = [b[0] for b in B if t-16<=b[0]<=t]
        after = [b for b in B if t<b[0]<=t+8]
        if len(before)<2 or not t-8<=before[-1]<s or not after or starts[after[0][0]]>1:
            continue
        if any(u<=t<v and b in (a,1) for u,v,_,b,*_ in events):
            continue
        end,_,j,*_ = after[0]
        context = [float(t-before[-1]),float(before[-1]-before[-2]),sum(q>=t-8 for q in before),
                   sum(t-8<=r[0]<=t and r[3]!=1 for r in events),float(t-s),int(k=='1+1+3')]
        wait = float(end-t)
        if five:
            same = [v for v in past if v[0]<s and v[1]==a]
            diff = [v for v in past if v[0]<s and v[1]!=a]
            if same and diff and day!='103':
                roles[i] = day,wait,context,[[same[-1][2]],[diff[-1][2]]],[j,same[-1][3],diff[-1][3]]
            past.append((end,a,wait,i))
        refs = [r for r in events if r[1]<s and r[3]==a and len(r[-1])==len(x) and (not five or r[4]==k)]
        if not refs:
            continue
        ref = max(refs,key=lambda r:r[1])
        z = ref[-1]
        if five:
            extra = [[abs(log(x[l+1]/x[l])-log(z[l+1]/z[l]))] for l in (2,0)]
            dest = later if day=='103' else shapes
        elif day!='103':
            extra = [[dist(centered(x[p]),centered(z[p]))] for p in (slice(-3,None),slice(0,3))]
            dest = longer
        else:
            continue
        dest[i] = day,wait,context,extra,[j,ref[2]]
recount(shapes,'shape0',3,8)
recount(roles,'role0',3,8)
recount(longer,'longer',3,8,True)
if later:
    y = np.array([r[1] for r in later.values()])
    print('103a',len(later),[np.mean(abs(fit(shapes|later,list(later),j,8)-y)) for j in range(3)])
else:
    print('103a empty')
