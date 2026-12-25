"""Independent coverage audit only. Reads S01, W02 manifest and S2L manifest."""
import csv, sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path

def rows(path, digest):
    p = Path(path)
    if sha256(p.read_bytes()).hexdigest() != digest:
        raise ValueError('Wrong input file')
    with p.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

s, w, l = sys.argv[1:]
calls = dict(enumerate(rows(s, '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'), 2))
dives = rows(w, '12b3e74147c3ee497712ee967bd9b88346ae4936aa61e3519be10cac7efb1429')
listener = rows(l, 'ae7ab44c0364e30ad1638c253ef9f81486bacaed2999dc1a867b41c36a8a3b3a')
selected = set('sw106a sw114b sw119a sw061b sw078a sw085a sw090a'.split())
# W02 suspected release times, in tag seconds, plus the 30 s guard below.
release = dict(sw061b=26830, sw078a=35600, sw085a=34260, sw090b=32485,
               sw106a=30655, sw106b=32175, sw114b=23390, sw119a=33470, sw119b=31620)
times, gaps, recs, bad = {}, {}, defaultdict(list), set()
wearer = defaultdict(list)
for i, c in calls.items():
    rec = c['REC']
    tag = rec[:6]
    n = int(c['nClicks'])
    times[i] = t = D(c['TsTo'])
    recs[rec].append(i)
    gaps[i] = g = [D(c[f'ICI{k}']) for k in range(1, n)]
    if any(x <= 0 for x in g) or t+sum(g) >= release.get(tag, 10**9)-30:
        bad.add(i)
    elif c['Whale']=='1':
        wearer[tag[:5], n].append(i)
for ids in recs.values():
    ids.sort(key=lambda i: (times[i], i))
    counts = Counter(times[i] for i in ids)
    bad.update(i for i in ids if counts[times[i]]>1)

def audit(d):
    b = int(d['dialogue_row'])
    c, tag = calls[b], d['tag']
    assert tag == c['REC'][:6] and c['Whale']=='1' and len(gaps[b])>=4
    fifth = times[b]+sum(gaps[b][:4])
    assert int(fifth-times[b] < D('.5')) == int(d['fast'])
    if tag not in selected:
        return 'alternate tag'
    if b in bad:
        return 'B flagged'
    if any(calls[q]['REC'][:6] != tag and all(abs(x-y)<D('.002') for x,y in zip(gaps[q],gaps[b]))
           for q in wearer[tag[:5],len(gaps[b])+1]):
        return 'disputed'
    order = recs[c['REC']]
    j = order.index(b)
    if j==0:
        return 'no prior'
    a = order[j-1]
    if a in bad or calls[a]['Whale']=='1':
        return 'invalid prior'
    if times[b]-times[a]>4:
        return 'distant prior'
    if fifth-times[a]<D('.5'):
        return 'incomplete prefix'
    if j+1<len(order) and times[order[j+1]]<=fifth:
        return 'intervening onset'
    return 'kept'

def miss(d, target):
    return d['descending'] != d[target]

kept = [d for d in dives if audit(d)=='kept']
print('W02 selection', dict(Counter(map(audit,dives))))
print('W02 retained CSV lines', [int(d['dialogue_row']) for d in kept])
print('W02 retained by date',dict(Counter(d['date'] for d in kept)))
print('W02 motion errors and selection',[(d['dialogue_row'], audit(d)) for d in dives if miss(d,'away')])
for name,records,label in [('W02',dives,'away'),('W02 pairs',kept,'away'),('S2L',listener,'departed')]:
    print(name, len(records), 'positive by date',dict(Counter(d['date'] for d in records if d[label]=='1')),
          'motion errors by date',dict(Counter(d['date'] for d in records if miss(d,label))))
key = lambda d: (d['row'],d['whale'],d['fast'])
freq = Counter(map(key,listener))
print('S2L keys',len(freq),'singletons',sum(n==1 for n in freq.values()),
      'repeated-key rows',sum(n for n in freq.values() if n>1))
print('S2L counts of rows sharing each departure key', [freq[key(d)] for d in listener if d['departed']=='1'])
