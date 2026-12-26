"""Variable-range model on all connected sw091a/b switch chains."""
import csv
from collections import Counter
from datetime import datetime
from decimal import Decimal as D
from hashlib import sha256
from heapq import heappop, heappush
from itertools import combinations, product
from math import floor, sqrt, hypot
from pathlib import Path
import sys
from scipy.io import loadmat

base = Path(sys.argv[1])
files = [base/'S19A/retagged.csv'] + [base/f'S06/sw15_091{x}prh10.mat' for x in 'ab']
assert [sha256(f.read_bytes()).hexdigest() for f in files] == [
    '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
    'f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e',
    'b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853']
pressure = [loadmat(f, variable_names=['p'])['p'].ravel() for f in files[1:]]
rows = [[], []]
t, end, ici, focal, rec = {}, {}, {}, {}, {}
with files[0].open(encoding='utf-8-sig') as f:
    for i, x in enumerate(csv.DictReader(f), 2):
        if x['Tag'] not in ('sw091a', 'sw091b'):
            continue
        if datetime.strptime(x['Date'].replace('-', '/'), '%d/%m/%Y').date().isoformat() != '2015-04-01':
            continue
        rows[int(x['Tag']=='sw091b')].append(i)
        t[i] = D(x['TsTo'])
        ici[i] = [D(x[f'ICI{k}']) for k in range(1, int(x['nClicks']))]
        end[i] = t[i] + sum(ici[i])
        rec[i] = x['REC'].strip()
        focal[i] = int(D(x['Focal']))
tol = D('.002')
pairs = {(i,j): t[j]-t[i] for i,j in product(*rows)
         if len(ici[i]) == len(ici[j]) and all(abs(x-y)<=tol for x,y in zip(ici[i], ici[j]))}
votes = Counter(floor(v+D('.5')) for v in pairs.values())
anchor = votes.most_common(1)[0][0]
near = [p for p,v in pairs.items() if abs(v-anchor)<=D('1.5')]
freq = Counter(i for p in near for i in p)
events = sorted((p for p in near if all(freq[i]==1 for i in p)), key=lambda p:(t[p[0]],p))
bad = {k for side in rows for i,j in combinations(side,2) if rec[i]==rec[j]
       and min(end[i],end[j])>=max(t[i],t[j]) for k in (i,j)}
chains = []
for p,q in zip(events,events[1:]):
    if bad.intersection(p+q) or any(not rec[i] or rec[i]!=rec[j] or t[j]-t[i]>8
                                   or t[j]-end[i]<=tol for i,j in zip(p,q)):
        continue
    if {tuple(focal[i] for i in v) for v in (p,q)} != {(1,0),(0,1)}:
        continue
    if chains and chains[-1][-1]==p:
        chains[-1].append(q)
    else:
        chains.append([p,q])
assert (len(pairs),len(events),sum(len(c)-1 for c in chains),sum(map(len,chains)))==(88,60,19,23)


def options(data, left, right):
    # Offset coordinates in metres relative to the integer-second anchor.
    sets = []
    for lag,s,d,h in data:
        a,b = sorted((s*(lag-left),s*(lag-right)))
        choices = []
        for r in (0,1):
            lo = max(d,a+2*r*h-1.5)
            hi = b+2*r*h+1.5
            if hi>=d-1e-10:
                hi = max(hi,d)
                choices.append((sqrt((lo-d)*(lo+d)),sqrt((hi-d)*(hi+d)),r))
        assert choices
        sets.append(choices)
    return sets


def best(sets):
    # Slide the lower end of a covering segment right until some upper endpoint binds.
    best_span = float('inf')
    for x in sorted({b for choices in sets for _,b,_ in choices}):
        if any(max(b for _,b,_ in choices)<x for choices in sets):
            break
        points = [min((max(a,x),r) for a,b,r in choices if b>=x) for choices in sets]
        span = max(y for y,_ in points)-x
        if span<best_span:
            best_span, selected = span,points
    return best_span, selected


def bounds(data,L,U):
    queue = [(best(options(data,L,U))[0],L,U)]
    upper = float('inf')
    while queue[0][0]<upper-.009:
        _,a,b = heappop(queue)
        z = (a+b)/2
        span,points = best(options(data,z,z))
        if span<upper:
            upper,witness = span,(z,points)
        for l,u in [(a,z),(z,b)]:
            heappush(queue,(best(options(data,l,u))[0],l,u))
    return queue[0][0],upper,witness


out, detail = [], []
for chain in chains:
    if len(chain)<3:
        continue
    for rev in (0,1):
        data = []
        for i,j in chain:
            dep = [max(float(pressure[k][floor(10*t[x])]),0.) for k,x in enumerate((i,j))]
            owner = focal[j]^rev
            data.append((float((t[j]-t[i]-anchor)*1500),1-2*owner,abs(dep[0]-dep[1]),dep[owner]))
        L = max(lag+d-2*h-1.5 for lag,s,d,h in data if s==-1)
        U = min(lag-d+2*h+1.5 for lag,s,d,h in data if s==1)
        name = 'reversed' if rev else 'listed'
        row = dict(first_A=chain[0][0],last_A=chain[-1][0],events=len(chain),roles=name,
                   lower_s=anchor+L/1500,upper_s=anchor+U/1500,gap_ms=max(0,L-U)/1.5,
                   span_lower_m='',span_upper_m='',offset_s='')
        if L<=U:
            lb,ub,(z,pts) = bounds(data,L,U)
            assert -1e-8<=ub-lb<=.01
            row.update(span_lower_m=lb,span_upper_m=ub,offset_s=anchor+z/1500)
            for (i,j),(lag,s,d,h),(H,r) in zip(chain,data,pts):
                err = (lag-s*(hypot(H,d)-2*r*h)-z)/1.5
                assert abs(err)<=1+1e-8
                detail.append(dict(first_A=chain[0][0],roles=name,A=i,B=j,owner='A' if s==1 else 'B',
                                   reflected=r,H_m=H,residual_ms=err))
        out.append(row)
for suffix,records in [('',out),('-witness',detail)]:
    if records:
        with Path(__file__).with_name('id-bandnull-jointpath'+suffix+'.csv').open('w',newline='') as f:
            w = csv.DictWriter(f, fieldnames=records[0],lineterminator='\n')
            w.writeheader()
            w.writerows(records)
print(anchor,[(chain[0],len(chain)) for chain in chains])
