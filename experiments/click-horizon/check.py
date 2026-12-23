"""Scalar profile rebuild and transfer with fixed historical profiles."""
import csv
import sys
from collections import defaultdict, Counter
from decimal import Decimal
from math import dist, log, exp as exponential
from pathlib import Path
from runpy import run_path
from statistics import fmean

root = Path(sys.argv[1])
exp = Path(__file__).resolve().parents[1]
cat = run_path(str(exp/'caller-by-type/run.py'))
_,old,late = cat['read'](root/'DominicaCodas.csv')
output = Path(sys.argv[2]).read_text().splitlines()
pred = {(int(f[1]),int(f[2])):list(map(int,f[4:])) for f in map(str.split,output) if f[0]=='call'}


def balanced(pairs):
    a = defaultdict(list)
    for key,value in pairs:
        a[key].append(value)
    return fmean(map(fmean,a.values()))


def by_id(rows):
    names = set(c.name for c,v in rows)
    return fmean(balanced((c.day,v) for c,v in rows if c.name==w) for w in names)


pool = {}
for k in (7,8,9):
    block = old[f'{k}i',k]
    pool[k] = [c for c in block if len({b.day for b in block if b.name==c.name})>=2]


def reference(k,omit):
    return [by_id([(c,log(c.gaps[j])) for c in pool[k] if c.day!=omit]) for j in range(k-1)]


def guess(gaps,m,refs):
    return min(refs,key=lambda k:dist(refs[k][:m-1],list(map(log,gaps[:m-1]))))


for start in (7,8):
    for m in range(2,start+1):
        rates = []
        for k in range(start,10):
            results = []
            for c in pool[k]:
                label = guess(c.gaps,m,{j:reference(j,c.day) for j in range(start,10)})
                assert label==pred[start,c.line][m-2]
                results.append((c,int(label==k)))
            rates.append(by_id(results))
        print('rebuilt',start,m,fmean(rates),rates)


refs = {k:reference(k,None) for k in (8,9)}
samples = {'late':[(c.day,k,c.gaps) for k in (8,9) for c in late[f'{k}i',k]],
           'typed':[], 'physical':[]}
recs = defaultdict(list)
with (root/'roles.csv').open(encoding='utf-8-sig') as stream:
    for i,r in enumerate(csv.DictReader(stream),2):
        rec = r['REC']
        if rec[2:6] not in '106a 114b 119b 061b 078a 085a 090a'.split():
            continue
        if rec in {'sw061b002_14375','sw085a001_1109','sw085a002_9376'}:
            continue
        gaps = tuple(filter(bool,(Decimal(r[f'ICI{j}']) for j in range(1,min(41,int(r['nClicks']))))))
        recs[rec].append((i,Decimal(r['TsTo']),r['Whale']=='1',gaps,r['guy_coda_type']))
trials = {}
for rec,events in recs.items():
    for i,s,wear,gaps,kind in events:
        if not wear or len(gaps)<6:
            continue
        k = len(gaps)+1
        trials[i] = (k,any(s<t<s+sum(gaps[:6]) for _,t,b,_,_ in events if not b))
        if k in (8,9):
            samples['physical'].append((rec[2:6],k,gaps))
            if kind==f'{k}i':
                samples['typed'].append((rec[2:6],k,gaps))
assert trials=={int(f[2]):(int(f[3]),f[4]=='True') for f in map(str.split,output) if f[:2]==['trial','False']}
print('confirmed',Counter(trials.values()))
for label,rows in samples.items():
    print(label,Counter((d,k) for d,k,x in rows))
    for m in (4,7,8):
        hits = [(k,int(k==guess(x,m,refs))) for d,k,x in rows]
        if len(set(k for k,v in hits))==2:
            print(label,m,Counter(hits),balanced(hits))

from statistics import median
for k,r in refs.items():
    print('reference ms',k,[round(1000*exponential(v),1) for v in r])
all8 = [(rec[2:6],k,g,kind) for rec,events in recs.items()
        for _,_,wear,g,kind in events if wear and (k:=len(g)+1)>=8]
print('eights',Counter(kind for d,k,g,kind in all8 if k==8))
for end in (9,100):
    block = [(d,min(k,9),g) for d,k,g,_ in all8 if k<=end]
    for k in (8,9):
        ratios = [float(x[6]/x[5]) for d,n,x in block if n==k]
        print(end,k,len(ratios),median(ratios),sum(t>1 for t in ratios))
    for m in (4,7,8):
        hits = [(d,n,int(n==guess(x,m,refs))) for d,n,x in block]
        both = sorted({d for d,n,v in hits if n==8}&{d for d,n,v in hits if n==9})
        daily = [balanced((n,v) for d,n,v in hits if d==day) for day in both]
        print(end,m,balanced((n,v) for d,n,v in hits),both,daily,fmean(daily))
print('all outcomes',Counter((min(k,9),guess(x,8,refs)) for d,k,x,_ in all8))
