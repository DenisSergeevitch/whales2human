"""Do two annotated roles maintain a running click balance?"""
import csv
import sys
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from fractions import Fraction as F
from hashlib import file_digest
from itertools import accumulate, combinations, pairwise, product
from math import comb
from pathlib import Path
from statistics import mean

PIN = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
CLOCK = 10_000_000
path = Path(sys.argv[1])
with path.open('rb') as f:
    if file_digest(f,'sha256').hexdigest()!=PIN:
        raise ValueError('Unexpected S19A version')

def excerpts():
    tags = defaultdict(Counter)
    pools = defaultdict(list)
    with path.open(newline='') as f:
        data = csv.reader(f)
        h = next(data)
        rows = list(data)
    for i,r in enumerate(rows,2):
        def at(name):
            return r[h.index(name)]
        day,month,year = at('Date').split('-')
        month = {'מרץ':'03','מאי':'05'}.get(month,month)
        d = f'{int(year):04d}-{int(month):02d}-{int(day):02d}'
        tag = at('Tag')
        tags[d][tag] += 1
        n = int(at('nClicks'))
        t = round(F(at('TsTo'))*CLOCK)
        v = [t]
        for j in range(1,n):
            gap = at('ICI'+str(j)) if j<=40 else ''
            v.append(v[-1]+round(F(gap or 0)*CLOCK))
        pools[d,tag].append((t,i,at('REC'),int(at('Whale')),v))
    print('file',len(rows),len(tags))
    for d in sorted(tags):
        stream = min(k for k,c in tags[d].items() if c==max(tags[d].values()))
        segments = defaultdict(list)
        for t,i,rec,w,v in sorted(pools[d,stream]):
            segments[rec].append((w,v))
        print('flow',d,stream,tags[d][stream],len(segments))
        for rec,seq in segments.items():
            ids = sorted({w for w,v in seq})
            if len(ids)!=2 or len({v[0] for w,v in seq})!=len(seq):
                continue
            series = [[v for w,v in seq if w==k] for k in ids]
            if any(len(v)<3 or any(y<=x for x,y in pairwise(v)) for _,v in seq):
                continue
            if any(len(s)<3 or any(u[-1]>v[0] for u,v in pairwise(s)) for s in series):
                continue
            x,y = [[t for v in s for t in v] for s in series]
            close = any(500*abs(p-q)<=CLOCK for p in x for q in y)
            yield d,rec,close,[(ids.index(w),len(v),v[-1]-v[0]) for w,v in seq]


def scores(rows):
    byrole = [[(n,t) for w,n,t in rows if w==i] for i in (0,1)]
    a,b = [[n for n,t in x] for x in byrole]
    target = len(a)
    # Group identical counts, weight by binomial multiplicity.
    ways = {(0,0):1}
    for size,mult in Counter(a+b).items():
        nxt = Counter()
        for (k,s),weight in ways.items():
            for j in range(min(mult,target-k)+1):
                nxt[k+j,s+j*size] += weight*comb(mult,j)
        ways = nxt
    total = sum(a+b)
    value = sum(w*abs(2*s-total) for (k,s),w in ways.items() if k==target)
    yield 1,abs(sum(a)-sum(b)),value/comb(len(rows),target)
    levels,changes = [],[]
    for j in range(len(b)):
        for i in range(len(a)):
            hist = [[],[]]
            deviations = defaultdict(list)
            prefix = []
            for w,n,t in rows:
                x = [a,b][w]
                now = x[([i,j][w]+len(hist[w]))%len(x)]
                if all(hist) and sum(hist[w])!=sum(hist[1-w]):
                    deficit = sum(hist[w])<sum(hist[1-w])
                    deviations[deficit].append(now-sum(hist[w])/len(hist[w]))
                hist[w].append(now)
                prefix.append(abs(sum(hist[0])-sum(hist[1])))
            levels.append(mean(prefix[:-1]))
            changes.append(mean(deviations[True])-mean(deviations[False])
                           if len(deviations)==2 else None)
    yield 2,levels[0],mean(levels)
    if changes[0] is not None:
        yield 3,changes[0],mean(x for x in changes if x is not None)
    local,overall = [],[]
    for seq in byrole:
        for i,(n,t) in enumerate(seq):
            for j,(k,u) in enumerate(seq):
                if n<=k:
                    continue
                saving = float(F((n-1)*u-(k-1)*t,(k-1)*10_000))
                overall.append(saving)
                if abs(i-j)==1:
                    local.append(saving)
    if local:
        yield 4,mean(local),mean(overall)

groups = defaultdict(lambda: defaultdict(list))
worse = {}
for date,rec,near,rows in excerpts():
    period = 'dev' if date<'2015-04-01' else 'later'
    for j,x,y in scores(rows):
        gain = (x-y)*(1 if j>=3 else -1)
        key = period,j
        if key not in worse or gain<worse[key][0]:
            worse[key] = gain,date,rec,x,y
        groups[period,'main',j][date].append((x,y))
        if not near:
            groups[period,'apart',j][date].append((x,y))
for (period,mode,j),days in sorted(groups.items()):
    pairs = []
    for date,v in sorted(days.items()):
        x,y = map(mean,zip(*v))
        print('day',period,mode+str(j),date,len(v),f'{x:.7f}',f'{y:.7f}')
        pairs.append((x,y))
    x,y = map(mean,zip(*pairs))
    gains = [(a-b)*(1 if j>=3 else -1) for a,b in pairs]
    omit = [mean(gains[:i]+gains[i+1:]) for i in range(len(gains))] if len(gains)>1 else [float('nan')]
    print(period,mode+str(j),sum(map(len,days.values())),len(days),f'{x:.7f}',f'{y:.7f}',
          'wins',sum(g>0 for g in gains),'min',f'{min(omit):.7f}','max',f'{max(omit):.7f}')
    if mode=='main':
        gain,date,rec,x,y = worse[period,j]
        print('worst',period,j,date,rec,f'{x:.7f}',f'{y:.7f}')
