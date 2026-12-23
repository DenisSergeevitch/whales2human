"""Reconstruct consecutive pairs, then randomize complete excursions analytically."""
from collections import Counter,defaultdict
from decimal import Decimal as D
from statistics import fmean
from pathlib import Path
import sys
import csv
import numpy as np

root,out = map(Path,sys.argv[1:])
sections = defaultdict(set)
with (root/'dialogues.csv').open(encoding='utf-8-sig') as stream:
    for r in csv.DictReader(stream):
        if r['REC'].startswith('sw061b'):
            sections[D(r['TsTo'])].add(r['REC'][6:9])
blocks = defaultdict(list)
tiny = set()
tree = {}
with (root/'roles.csv').open(encoding='utf-8-sig') as stream:
    for i,r in enumerate(csv.DictReader(stream),2):
        rec = r['REC']
        if rec[2:6] not in '106a 114b 119b 061b 078a 085a 090a'.split() or rec in (
                'sw061b002_14375','sw085a001_1109','sw085a002_9376'):
            continue
        s = D(r['TsTo']).quantize(D('.0000001'))
        if rec=='sw061b00':
            sec, = sections[s]
            rec += sec
        g = [D(r[f'ICI{j}']).quantize(D('.0000001')) for j in range(1,min(41,int(r['nClicks'])))]
        if min(filter(bool,g),default=1)<D('.01'):
            tiny.add(i)
        tree[i] = r['decision_tree_coda_type']
        blocks[rec].append((s,s+sum(g),int(r['Whale'])==1,i,r['guy_coda_type']))
lines = [s.split() for s in out.read_text().splitlines()]
ref = {int(q[2]):q for q in lines if q[0]=='pair'}


def excursions(seq):
    total = 0
    for b in set(seq):
        ix = [j for j,v in enumerate(seq) if v==b]
        m = len(ix)-1
        if not m:
            j = ix[0]
            total += 0<j<len(seq)-1 and seq[j-1]==seq[j+1]!=b
            continue
        first = [seq[j+1] for j in ix[:-1]]
        last = [seq[j-1] for j in ix[1:]]
        if ix[0]:
            a = seq[ix[0]-1]
            total += first.count(a)/m
        if ix[-1]<len(seq)-1:
            a = seq[ix[-1]+1]
            total += last.count(a)/m
        # Each ordered pair of different excursions is adjacent with probability 1/m.
        total += sum(a==c!=b and u!=v for u,a in enumerate(last) for v,c in enumerate(first))/m
    return total


def rebuild(clean):
    chains = []
    pairs = {}
    for rec,events in blocks.items():
        prev = None
        for s,e,w,i,a in sorted(events):
            if not w:
                continue
            if clean and i in tiny:
                prev = None
                continue
            if prev is None or not 0<s-prev[1]<=8:
                chains.append((rec[:6],[]))
                streak = 1
            else:
                t,v,j,k = prev
                other = [u for u,_,b,_,_ in events if not b]
                features = [float(v-t),streak,float(s-v),sum(0<t-u<=8 for u in other),int(any(v<u<s for u in other))]
                pairs[j] = (rec[:6],k,features,int(k!=a))
                if not clean:
                    q = ref[j]
                    assert (q[1],int(q[3]),q[4],q[5])==(rec[:6],i,k,a)
                    np.testing.assert_allclose(features,list(map(float,q[6:])),atol=1e-9)
                streak = streak+1 if k==a else 1
            chains[-1][1].append(a)
            prev = s,e,i,a
    byday = defaultdict(lambda:np.zeros(7))
    for d,z in chains:
        n = len(z)
        same = sum(a==b for a,b in zip(z,z[1:]))
        expect = sum(z.count(a)-1 for a in z)/n
        trips = [(a,b,c) for a,b,c in zip(z,z[1:],z[2:]) if a!=b]
        hits = sum(a==c for a,b,c in trips)
        excess = sum((a==b)-(z.count(a)-1)/max(1,n-1) for a,b in zip(z,z[1:]) if a!='1+1+3')
        byday[d] += [n-1,same,expect,len(trips),hits,excursions(z),excess]
    print('total',clean,np.sum(list(byday.values()),axis=0))
    if not clean:
        assert ref.keys()==pairs.keys()
        for d,x in sorted(byday.items()):
            print('verified',d,x)
    return pairs


def regress(rows,wearer=False):
    days,k,x,y = map(np.array,zip(*rows.values()))
    ids = np.where(days=='sw085a','sw078a',days) if wearer else days
    loss = []
    for d in sorted(set(ids)):
        test = ids==d
        scores = []
        for cols in [[0,1,3],[0,1,2,3],[0,1,2,3,4]]:
            b = np.column_stack([x[:,cols],k[:,None]==np.unique(k)])
            sd = b[~test].std(0)
            z = (b-b[~test].mean(0))/np.where(sd>1e-9,sd,1)
            a = np.column_stack([np.ones(len(y)),z])
            ridge = np.sqrt(10)*np.eye(a.shape[1])[1:]
            coef = np.linalg.lstsq(np.vstack([a[~test],ridge]),np.r_[y[~test],np.zeros(len(ridge))],rcond=None)[0]
            scores.append((np.clip(a[test]@coef,0,1)-y[test])**2)
        for day in sorted(set(days[test])):
            loss.append(np.array(scores)[:,days[test]==day].mean(1))
    print('loss',wearer,np.mean(loss,0),sum(a>b for a,b,c in loss))
    return np.mean(loss,0)


main = rebuild(False)
assert np.allclose(regress(main)[1:],[.1403458,.14010163],atol=1e-7,rtol=0)
regress(main,True)
regress(rebuild(True))
matched = defaultdict(lambda:[[],[]])
for d,k,x,y in main.values():
    matched[d,k][int(x[2]<=2)].append(y)
byday = defaultdict(list)
for (d,k),(long,short) in matched.items():
    if short and long:
        byday[d].append(fmean(short)-fmean(long))
print('short',[(d,len(v),round(fmean(v),4)) for d,v in sorted(byday.items())],fmean(fmean(v) for v in byday.values()))
print('motif',Counter((tree[int(q[3])],int(q[3]) in tiny) for q in lines if q[0]=='path' and q[5:]==['1+1+3','6i','1+1+3']))
