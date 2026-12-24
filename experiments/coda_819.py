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

def ticks(s):
    return round(Decimal(s or 0)*CLOCK)


def excerpts():
    groups = defaultdict(lambda: defaultdict(list))
    with path.open(newline='') as f:
        for i,r in enumerate(csv.DictReader(f),2):
            d = datetime.strptime(r['Date'].replace('מרץ','03').replace('מאי','05'),
                                  '%d-%m-%Y').date().isoformat()
            g = tuple(ticks(r.get(f'ICI{j}')) for j in range(1,int(r['nClicks'])))
            groups[d][r['Tag']].append((ticks(r['TsTo']),i,int(r['Whale']),g,r['REC']))
    print('file',sum(len(x) for v in groups.values() for x in v.values()),len(groups))
    for d,streams in sorted(groups.items()):
        tag = min(streams,key=lambda s:(-len(streams[s]),s))
        recs = defaultdict(list)
        for t,i,who,g,rec in sorted(streams[tag]):
            recs[rec].append((t,who,g))
        print('flow',d,tag,len(streams[tag]),len(recs))
        for rec,seq in recs.items():
            roles = Counter(w for t,w,g in seq)
            if len(roles)!=2 or min(roles.values())<3 or len({v[0] for v in seq})<len(seq):
                continue
            ends = {}
            marks = []
            rows = []
            for t,w,g in seq:
                if len(g)<2 or min(g)<=0 or t<ends.get(w,-1):
                    break
                ends[w] = t+sum(g)
                marks.extend((u,w) for u in accumulate(g,initial=t))
                rows.append((int(w==max(roles)),len(g)+1,sum(g)))
            else:
                close = any(a!=b and y-x<=20_000 for (x,a),(y,b) in pairwise(sorted(marks)))
                yield d,rec,close,rows


def null(counts,k):
    # Number of subsets with each cardinality and sum.
    dp = [Counter() for _ in range(k+1)]
    dp[0][0] = 1
    for n in counts:
        for j in range(k,0,-1):
            for z,ways in dp[j-1].items():
                dp[j][z+n] += ways
    total = sum(counts)
    assert sum(dp[k].values())==comb(len(counts),k)
    return sum(abs(total-2*z)*ways for z,ways in dp[k].items())/comb(len(counts),k)


def scores(rows):
    order = [w for w,n,d in rows]
    a,b = [[n for w,n,d in rows if w==k] for k in [0,1]]
    yield 1,abs(sum(a)-sum(b)),null(a+b,min(len(a),len(b)))

    def run(x,y):
        pools = [iter(x),iter(y)]
        totals = [0,0]
        seen = [0,0]
        gaps = []
        residual = [[],[]]
        for w in order:
            n = next(pools[w])
            if min(seen)>0 and totals[0]!=totals[1]:
                diff = n-totals[w]/seen[w]
                residual[int(totals[w]<totals[1-w])].append(diff)
            totals[w] += n
            seen[w] += 1
            gaps.append(abs(totals[1]-totals[0]))
        change = mean(residual[1])-mean(residual[0]) if all(residual) else None
        return mean(gaps[:-1]),change
    rotations = [run(a[i:]+a[:i],b[j:]+b[:j])
                 for i,j in product(range(len(a)),range(len(b)))]
    h2,h3 = rotations[0]
    yield 2,h2,mean(r[0] for r in rotations)
    if h3 is not None:
        yield 3,h3,mean(v for _,v in rotations if v is not None)
    def saving(p,q):
        (n,t),(m,u) = sorted((p,q))
        return (t*(m-1)/(n-1)-u)/10_000
    adj,allpairs = [],[]
    for k in [0,1]:
        own = [(n,d) for w,n,d in rows if w==k]
        adj.extend(saving(p,q) for p,q in pairwise(own) if p[0]!=q[0])
        allpairs.extend(saving(p,q) for p,q in combinations(own,2) if p[0]!=q[0])
    if adj:
        yield 4,mean(adj),mean(allpairs)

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
