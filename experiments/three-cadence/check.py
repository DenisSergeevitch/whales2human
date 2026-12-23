"""Independently enumerate primary windows with decimal clocks."""
from decimal import Decimal as D
from collections import defaultdict,Counter
from statistics import fmean
from pathlib import Path
from math import log
import sys
import csv

root,out = map(Path,sys.argv[1:])
sections = defaultdict(set)
with (root/'dialogues.csv').open(encoding='utf-8-sig') as stream:
    for r in csv.DictReader(stream):
        if r['REC'].startswith('sw061b'):
            sections[D(r['TsTo'])].add(r['REC'][6:9])
blocks = defaultdict(list)
with (root/'roles.csv').open(encoding='utf-8-sig') as stream:
    for i,r in enumerate(csv.DictReader(stream),2):
        rec = r['REC']
        if rec[2:6] not in '106a 114b 119b 061b 078a 085a 090a'.split() or rec in (
                'sw061b002_14375','sw085a001_1109','sw085a002_9376'):
            continue
        s = D(r['TsTo']).quantize(D('.0000001'))
        if rec=='sw061b00':
            key, = sections[s]
            rec += '_'+key
        e = s+sum(D(r[f'ICI{j}']).quantize(D('.0000001')) for j in range(1,min(41,int(r['nClicks']))))
        blocks[rec].append((s,e,int(r['Whale']),i))
lines = [x.split() for x in out.read_text().splitlines()]
expected = {k:sorted(tuple(q[1:]) for q in lines if q[0]==k) for k in ('entry','gap','bin','predict')}
found = defaultdict(list)
def add(key,*row):
    found[key].append(tuple(map(str,row)))


def credit(vals,who):
    best = min(vals)
    return float(vals[who-1]==best)/vals.count(best)


daily = defaultdict(list)
targets = Counter()
all_roles = []
disjoint = []
strict = []
gap_time = [0,0]
for rec,events in sorted(blocks.items()):
    events.sort()
    if not {1,2,3}<=set(c[2] for c in events):
        continue
    counts = Counter(x[0] for x in events)
    pair = [x for x in events if x[2]<3]
    third = [x for x in events if x[2]==3]
    for pos,(t,end,a,i) in enumerate(pair[:-1]):
        u,_,b,j = pair[pos+1]
        past = [v for v in events if 0<t-v[0]<=8]
        if pos and 1<u-t<=8 and {1,2}<=set(v[2] for v in past) and not any(0<=t-v[0]<=8 for v in third):
            entry = int(any(0<v[0]-t<=1 for v in third))
            add('entry',rec,pair[pos-1][3],i,j,entry,abs(log((u-t)/(t-pair[pos-1][0]))))
        stop = max(v[1] for v in pair[:pos+1])
        if D('.25')<=u-stop<=5:
            if a!=b:
                gap_time[0]+=u-stop
                gap_time[1]+=u-t
            for v,_,_,m in third:
                if t<=v<u:
                    add('gap',rec,i,j,m,int(a!=b),int(v>stop),int(D('.25')<=(v-stop)/(u-stop)<=D('.75')))
    slots = list(range(int(events[0][0]//8)+1,int((events[-1][0]-D('.0000001'))//8)))
    freq = Counter((int(t//8),r) for t,_,r,_ in events)
    n = Counter(int(t//8) for t,_,r,_ in events)
    changes = []
    for ix in slots[:-1]:
        if all(freq[ix,r]+freq[ix+1,r]>0 for r in (1,2,3)):
            v = [freq[ix+1,r]-freq[ix,r] for r in (1,2,3)]
            add('bin',rec,ix*8,*v)
            changes.append(v)
            all_roles.append(abs(n[ix+1]-n[ix]))
    if changes:
        daily[rec[2:6]].extend((abs(sum(x)),fmean(abs(sum(x[:2])+v[2]) for v in changes)) for x in changes)
    last = -100
    for pos,(t,end,a,i) in enumerate(events[:-1]):
        u,_,who,j = events[pos+1]
        if counts[t]!=1 or counts[u]!=1 or u-t>8 or who>3:
            continue
        h = [[s for s,_,b,_ in events if b==r and 0<=t-s<=16] for r in (1,2,3)]
        if any(len(v)<2 or t-v[-1]>8 for v in h):
            continue
        pred = [2*v[-1]-v[-2] for v in h]
        wins = [credit(vals,who) for vals in ([-v[-1] for v in h],[v[-1] for v in h],
                [-sum(t-s<=8 for s in v) for v in h],[abs(t-w) for w in pred])]
        add('predict',rec,i,j,who,*wins)
        targets[who]+=1
        if t-last>16:
            disjoint.append(wins)
            last = u
        strict.append((a,credit(pred,who),*wins))
for key in expected:
    if key=="entry":
        for a,b in zip(sorted(found[key]),expected[key]):
            assert abs(float(a[-1])-float(b[-1]))<1e-10 and a[:-1]==b[:-1],(a,b)
        assert len(found[key])==len(expected[key])
        print("verified",key,len(found[key]))
        continue
    assert sorted(found[key])==expected[key],key
    print('verified',key,len(found[key]))
print('time in silence',float(gap_time[0]/gap_time[1]))
print('including higher roles',fmean(all_roles))
for omit in sorted(daily):
    remaining = [x for d,rows in daily.items() if d!=omit for x in rows]
    print('delete',omit,*map(fmean,zip(*remaining)))
print("trio anchor only",len([v for v in strict if v[0]<=3]),*[sum(v[j] for v in strict if v[0]<=3) for j in (3,5)])
print('targets',targets,len(set(x[2] for x in found['predict'])))
print('noOverlap',len(disjoint),*map(fmean,zip(*disjoint)))
print('earliest',fmean(v[1] for v in strict),'fourth anchors',sum(v[0]>3 for v in strict))
print('entry dates',Counter(row[0][2:6] for row in found['entry'] if row[4]=='1'))
print('gap dates',Counter(row[0][2:6] for row in found['gap'] if row[4:6]==('1','1')))
