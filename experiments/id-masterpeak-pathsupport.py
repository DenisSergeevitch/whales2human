"""Reconstruct #3335 matching and audit forced binary path relations. Standard library."""
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal as D, getcontext
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import csv
import sys

getcontext().prec = 60
radius = D('.001')
anchors = {(2092,2377):(34,156), (2173,2460):(42,226)}


def read(path,digest):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest()!=digest:
        raise ValueError(path)
    return list(csv.DictReader(raw.decode('utf-8-sig').splitlines()))


def date(s):
    s = s.replace('מרץ','03').replace('מאי','05')
    return datetime.strptime(s,'%d-%m-%Y').date().isoformat()


def clocks(r):
    times = [D(r['TsTo'])]
    assert times[0].is_finite()
    for k in range(1,int(r['nClicks'])):
        gap = D(r.get(f'ICI{k}') or 0)
        if not gap.is_finite() or gap<=0:
            break
        times.append(times[-1]+gap)
    return times


def geometry(series):
    links = list(series)
    n = len(links)
    coords = [[((a+b)/2,b-a) for a,b in series[k]] for k in links]
    adj = [set() for _ in links]
    bad = 0
    for i in range(n):
        for j in range(i,n):
            if any(abs(y-z)>D('.006')*abs(t-u)+D('.002')
                   for (t,y),(u,z) in product(coords[i],coords[j])):
                if i==j:
                    bad+=1
                else:
                    adj[i].add(j)
                    adj[j].add(i)
    # Component coloring. A component can be flipped independently.
    component,bit = {},{}
    odd = False
    for i in range(n):
        if i in bit:
            continue
        component[i],bit[i] = i,0
        stack = [i]
        while stack:
            u = stack.pop()
            for v in adj[u]:
                if v not in bit:
                    component[v],bit[v] = i,1-bit[u]
                    stack.append(v)
                elif bit[v]==bit[u]:
                    odd = True

    # Independent parity check via Boolean transitive closure on two copies
    # per link. Every conflict flips parity. Verify all implied relations.
    reach = [1<<i for i in range(2*n)]
    for i in range(n):
        for j in adj[i]:
            for b in (0,1):
                reach[2*i+b] |= 1<<(2*j+1-b)
    for k in range(2*n):
        for i in range(2*n):
            if reach[i]>>k & 1:
                reach[i] |= reach[k]
    assert odd==any(reach[2*i]>>(2*i+1)&1 for i in range(n))
    possible = not (bad or odd)
    same = different = 0
    if possible:
        for i,j in combinations(range(n),2):
            equal = component[i]==component[j] and bit[i]==bit[j]
            unequal = component[i]==component[j] and bit[i]!=bit[j]
            assert equal==bool(reach[2*i]>>(2*j)&1)
            assert unequal==bool(reach[2*i]>>(2*j+1)&1)
            same+=equal
            different+=unequal
    pairs = n*(n-1)//2
    edges = sum(map(len,adj))//2
    return Counter(groups=1,links=n,clicks=sum(map(len,coords)),short=sum(len(v)<3 for v in coords),
                   internal_links=bad,internal_groups=int(bad>0),odd_only=int(not bad and odd),
                   edges=edges,one=int(not bad and edges==0),two=int(possible),
                   need_two=int(possible and edges>0),pairs=pairs,feasible=pairs*int(possible),
                   same=same,different=different,free=pairs*int(possible)-same-different,
                   infeasible=pairs*int(not possible))


data = dict(enumerate(read(sys.argv[1],'17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'),2))
pairs = read(sys.argv[2],'61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
catalogue = defaultdict(list)
blocks = {i:(r['Tag'],r['REC'],r['Bout']) for i,r in data.items()}
for r in pairs:
    if r['table']!='S19A':
        continue
    (a,i),(b,j) = sorted([(r['tag'],int(r['line'])),(r['other_tag'],int(r['other_line']))])
    assert a!=b and data[i]['Tag']==a and data[j]['Tag']==b
    d = date(data[i]['Date'])
    assert d==date(data[j]['Date'])
    catalogue[a,b].append((i,j))
assert all(len({date(data[i]['Date']) for i,j in rows})==1 for rows in catalogue.values())

times,streams = {},defaultdict(list)
tags = {tag for pair in catalogue for tag in pair}
for i,r in data.items():
    if r['Tag'] in tags:
        times[i] = clocks(r)
        streams[r['Tag']].extend((t,i) for t in times[i])
masked = set()
for seq in streams.values():
    seq.sort()
    for k,(t,i) in enumerate(seq):
        j = k+1
        while j<len(seq) and seq[j][0]-t<=radius:
            u,h = seq[j]
            if h!=i:
                masked.update([(t,i),(u,h)])
            j+=1


def matched(i,j):
    x,y = times[i],times[j]
    candidates = [(a,b) for a,b in product(x,y) if abs((a-x[0])-(b-y[0]))<=radius]
    left = Counter(a for a,b in candidates)
    right = Counter(b for a,b in candidates)
    return [(a,b) for a,b in candidates if left[a]==right[b]==1
            and (a,i) not in masked and (b,j) not in masked]


bouts = defaultdict(dict)
audit = defaultdict(Counter)
views = defaultdict(set)
for tags,rows in catalogue.items():
    d = date(data[rows[0][0]]['Date'])
    c = audit[d]
    endpoints = Counter(i for link in rows for i in link)
    for i in endpoints:
        views[d,i].add(tags)
    c.update(tag_pairs=1,catalogue=len(rows),duplicate_links=len(rows)-len(set(rows)),
             repeated_endpoints=sum(v>1 for v in endpoints.values()),
             excluded_reuse=0,empty=0,singletons=0,empty_groups=0)
    for i,j in rows:
        if endpoints[i]!=1 or endpoints[j]!=1:
            c['excluded_reuse']+=1
            continue
        retained = bouts[d,blocks[i],blocks[j]]
        marks = matched(i,j)
        if marks:
            retained[i,j] = marks
        else:
            c['empty']+=1
for d,c in audit.items():
    c['cross_pair_endpoints'] = sum(len(v)>1 for (day,i),v in views.items() if day==d)

def certificate(series):
    # Post-score check of the only infeasible group using exact integer ticks.
    def ticks(t):
        value = t*10**21
        assert value==int(value)
        return int(value)
    records = {key:[(ticks(a),ticks(b)) for a,b in v] for key,v in series.items()}
    edge = {}
    for u,v in combinations(records,2):
        peak = max(1000*abs((b-d)-(a-c))-3*abs((a-c)+(b-d))
                   for (a,b),(c,d) in product(records[u],records[v]))
        if peak>2*10**21:
            edge[frozenset((u,v))] = D(peak)/10**21
    triangles = [tr for tr in combinations(records,3)
                 if all(frozenset(pair) in edge for pair in combinations(tr,2))]
    assert len(triangles)==1 and len(edge)==12
    for u in triangles[0]:
        subset = {k:v for k,v in series.items() if k!=u}
        assert geometry(subset)['need_two']==1
        print('Omission restores two-path feasibility:',u,'marks:',len(series[u]))
    for pair in combinations(triangles[0],2):
        print('Lag contrast less rate allowance (ms):',pair,edge[frozenset(pair)])


groups = []
for (d,a,b),series in sorted(bouts.items()):
    if len(series)<2:
        audit[d]['singletons' if series else 'empty_groups']+=1
        continue
    counts = geometry(series)
    if counts["odd_only"]:
        certificate(series)
    code = str(min(series)[0])+'-'+str(min(series)[1])
    for key,expected in anchors.items():
        if key in series:
            assert (counts['links'],counts['clicks'])==expected
            code = 'anchor_'+str(key[0])
    groups.append((d,code,counts))
assert sum(code.startswith('anchor_') for d,code,c in groups)==2
dates = sorted(audit)
assert len(dates)==5
panels = [('all',dates)]+[('only_'+d,[d]) for d in dates]+[
          ('omit_'+d,[s for s in dates if s!=d]) for d in dates]
out = []


def emit(panel,c):
    assert c['pairs']==c['same']+c['different']+c['free']+c['infeasible']
    assert c['groups']==c['two']+c['internal_groups']+c['odd_only']
    fixed = c['same']+c['different']
    out.append(dict(panel=panel,**c,forced=fixed,
                    forced_all=fixed/c['pairs'] if c['pairs'] else '',
                    forced_feasible=fixed/c['feasible'] if c['feasible'] else ''))


for panel,keep in panels:
    c = Counter(dict.fromkeys(groups[0][2],0))
    for d in keep:
        c.update(audit[d])
    for d,code,vals in groups:
        if d in keep:
            c.update(vals)
    assert c['catalogue']==c['excluded_reuse']+c['empty']+c['singletons']+c['links']
    emit(panel,c)
for d,code,vals in groups:
    emit(d+'_'+code,vals)
with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
    w = csv.DictWriter(f,fieldnames=out[0],lineterminator='\n')
    w.writeheader()
    w.writerows(out)
