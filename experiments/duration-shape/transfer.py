"""Reconstruct 8i scores independently and challenge apparent transfer."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import combinations, permutations
from pathlib import Path
from statistics import mean

path = Path(sys.argv[1])
assert hashlib.sha256(path.read_bytes()).hexdigest() == '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'
freq, rows = Counter(), []
with path.open(encoding='utf-8-sig') as f:
    for i, r in enumerate(csv.DictReader(f), 2):
        if int(r['Date'][-4:]) > 2010:
            continue
        day = '-'.join(reversed(r['Date'].split('/')))
        x = tuple(Decimal(r['ICI'+str(j)]) for j in range(1,int(r['nClicks'])))
        freq[day, x] += 1
        w = r['IDN']
        if (r['CodaType'] in ('6i','7i','8i','9i') and len(w)==4 and w.isdigit()
                and 0 < int(w) < 9999 and min(x)>0 and len(r['Unit'])==1):
            rows.append((i, day, w, x))
data = defaultdict(dict)
for i,d,w,x in rows:
    if freq[d,x] == 1:
        data[len(x)+1][i] = (d,w,tuple(v.ln() for v in x))


def roster(n):
    days = defaultdict(set)
    for d,w,x in data[n].values():
        days[w].add(d)
    return {w for w in days if len(days[w])>=2}


def centered(x, pos):
    z = [x[j] for j in pos]
    return [v-mean(z) for v in z]


def predict(n, names, pos=(-4,-3,-2,-1), mode='day'):
    result = {}
    for i,(d,w,x) in data[8].items():
        if w not in names:
            continue
        samples = defaultdict(lambda: defaultdict(list))
        for t,u,z in data[n].values():
            if u not in names or t == d:
                continue
            if (mode == 'year' and t[:4]==d[:4]) or (mode=='past' and t>=d):
                continue
            samples[u][t].append(centered(z,pos))
        if set(samples) != set(names):
            continue
        test = centered(x,pos)
        def cost(u):
            def distance(ref):
                return sum((a-b)**2 for a,b in zip(test,ref)).sqrt()
            if mode == 'near':
                return min(distance(c) for group in samples[u].values() for c in group)
            return distance([mean(mean(c[j] for c in group) for group in samples[u].values())
                             for j in range(len(test))])
        costs = {u:cost(u) for u in names}
        winners = [u for u,v in costs.items() if v-min(costs.values()) <= Decimal('1e-10')]
        assert len(winners)==1
        result[i] = d,w,winners[0]
    return result


trials = defaultdict(dict)
for line in Path(sys.argv[2]).read_text().splitlines():
    if line.startswith('trial '):
        _, label, i, d,w,p = line.split()
        trials[label][int(i)] = d,w,p
checks = {}
for side,pos in [('start',range(4)),('end',range(3,7))]:
    for mode in ('mean','near'):
        checks[mode+'-'+side] = predict(8, roster(8), pos, mode)
for k in range(3,7):
    checks['drop'+str(k+1)] = predict(8,roster(8),[j for j in range(3,7) if j!=k])
for side,pos in [('start',range(3)),('end',range(4,7))]:
    for w in [None,*sorted(roster(8))]:
        checks[f'triple-{side}-{w}'] = predict(8,roster(8)-{w},pos)
for n in (6,7,9):
    ids = roster(8)&roster(n)
    checks[f'from{n}-False'] = predict(n,ids)
    checks[f'own{n}-False'] = predict(8,ids)
for label, values in checks.items():
    assert values == trials[label],label
print('verified',len(checks),'panels',sum(map(len,checks.values())),'trial rows')


def recalls(result, mapping):
    blocks = defaultdict(lambda: defaultdict(list))
    for d,w,p in result.values():
        blocks[w][d].append(int(mapping[p]==w))
    return {w:round(mean(map(mean,v.values())),8) for w,v in sorted(blocks.items())}


peers = sorted(roster(7)&roster(8)&roster(9))
assert peers == ['5560','5703','5727']
for n in (7,9):
    for ids in [peers,*combinations(peers,2)]:
        for mode in (['day','past','year'] if len(ids)==3 else ['day']):
            result = predict(n,ids,mode=mode)
            r = recalls(result,dict(zip(ids,ids)))
            print(n,mode,ids,len(result),r,round(mean(r.values()),6) if r else None)
            if len(ids)==3 and mode=='day':
                print('permutations',*[round(mean(recalls(result,dict(zip(ids,p))).values()),6)
                                       for p in permutations(ids)])

mapping = dict(zip(peers,peers))
both = set.intersection(*(set(predict(n,peers,mode='year')) for n in (7,9)))
for n in (7,9):
    base = predict(n,peers)
    opening = predict(n,peers,range(4))
    shift = predict(n,peers,mode='year')
    print('opening',n,recalls(opening,mapping),mean(recalls(opening,mapping).values()))
    for name, source in [('day',base),('year',shift)]:
        r = recalls({i:source[i] for i in both},mapping)
        print('matched',n,name,len(both),r,mean(r.values()) if r else None)
