"""Reconstruct queue cases directly from decimal CSV times."""
from decimal import Decimal as D
from collections import defaultdict,Counter
from pathlib import Path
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

expected = {}
for rec, rows in blocks.items():
    starts = defaultdict(list)
    for row in rows:
        starts[row[0]].append(row)
    times = sorted(starts)
    for t,u in zip(times,times[1:]):
        if len(starts[t]) != 1 or len(starts[u]) != 1 or u-t > 8:
            continue
        _,_,a,i = starts[t][0]
        _,_,b,k = starts[u][0]
        if b > 3:
            continue
        recent = [r for r in rows if t-8 <= r[0] <= t]
        counts = Counter(r[2] for r in recent)
        if min(counts[x] for x in (1,2,3)) == 0:
            continue
        order = list(dict.fromkeys(r[2] for r in sorted(recent,reverse=True) if r[2]<=3))
        ages = [min(max(0,t-e) for s,e,a0,_ in rows if s<=t and a0==x)
                for x in (1,2,3)]
        def credit(values):
            return int(values[b-1]==max(values))/values.count(max(values))
        expected[rec,i,k,b] = (int(order[-1]==b),credit(ages),int(order[1]==b),
                               int(b!=a)/(2 if a<=3 else 3),credit([counts[x] for x in (1,2,3)]))
seen = 0
for line in out.read_text().splitlines():
    if line.startswith('case '):
        _,rec,i,k,b,*scores = line.split()
        assert expected.pop((rec,int(i),int(k),int(b))) == tuple(map(float,scores))
        seen += 1
assert not expected and seen == 182
print('Verified all five scores on',seen,'cases')

# Work backwards from each target, reconstructing both prior choices.
pairs = set()
for rec, rows in blocks.items():
    sequence = sorted(rows)
    multiplicity = Counter(x[0] for x in rows)
    for j in range(2,len(sequence)):
        first, second, target = sequence[j-2:j+1]
        if any(multiplicity[x[0]] != 1 for x in (first,second,target)):
            continue
        if max(second[2],target[2]) > 3 or max(second[0]-first[0],target[0]-second[0]) > 8:
            continue
        history = {r[2]:r[0] for r in sequence[:j-1] if r[2]<=3}
        if len(history)!=3 or min(history.values()) < first[0]-8:
            continue
        winners = [a for a,t in history.items() if t==min(history.values())]
        if len(winners)!=1:
            continue
        previous = int(winners[0]==second[2])
        history[second[2]] = second[0]
        winners = [a for a,t in history.items() if t==min(history.values())]
        if len(winners)==1:
            pairs.add((rec,first[3],second[3],target[3],previous,int(winners[0]==target[2]),
                       int(min(history.values())>=second[0]-8)))
counts = Counter((x[-3],x[-2]) for x in pairs if x[-1])
for line in out.read_text().splitlines():
    if line.startswith('pair '):
        _,rec,*fields = line.split()
        pairs.remove((rec,*map(int,fields)))
assert not pairs
print('Verified consecutive predictions',counts)
