"""Rebuild T-1367 links from the click table and recalculate movement without NumPy differencing."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from hashlib import file_digest
from math import dist, isclose, log, sqrt
from pathlib import Path
from statistics import mean
import sys

from scipy.io import loadmat

S = 10**9
offsets = {'sw14_119ab':187017, 'sw15_078ac':246684, 'sw15_090ab':144972, 'sw15_091ab':201147}
tags = {p[:-2]+c for p in offsets for c in p[-2:]}
data = defaultdict(list)
with open(sys.argv[1],'rb') as f:
    assert file_digest(f,'sha256').hexdigest() == '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'
    f.seek(0)
    next(f)
    for line in f:
        row,s,name,z = line.split()
        tag = name.decode().strip('"')
        if tag in tags:
            data[tag].append((round(Decimal(s.decode())*S),int(row.strip(b'"'))))

pins = {Path(name).name:h for h,name in (s.split() for s in
        Path(__file__).with_name('pair-range.sha256').read_text().splitlines())}
with open(sys.argv[3]) as stream:
    rows = list(csv.DictReader(stream))
lookup = {(int(r['xid']),int(r['yid'])):r for r in rows}


def windows(tag, offset):
    seq = sorted(data[tag])
    valid = {}
    for i in range(len(seq)-4):
        t = [v+offset for v,_ in seq[i:i+5]]
        if all(S//4 <= b-a <= 3*S//2 for a,b in zip(t,t[1:])):
            valid[t[0]] = (seq[i][1],t)
    return valid


def signal(tag):
    name = tag+'prh10.mat'
    path = Path(sys.argv[2])/name
    with path.open('rb') as f:
        assert file_digest(f,'sha256').hexdigest() == pins[name]
    return loadmat(path, variable_names=['A'])['A']


def value(a, end):
    return log(1e-6+sqrt(mean(dist(a[t],a[t-1])**2 for t in range(end-49,end+1))))


def motion(a,k):
    return mean([value(a,k),value(a,k-50)]),value(a,k+50)


scores = []
changes = Counter()
seen = set()
for pair, cs in offsets.items():
    day = pair[:-2]
    x,y = [day+c for c in pair[-2:]]
    dx,dy = windows(x,0), windows(y,cs*10**7)
    ys = sorted(dy)
    pairs = []
    for s,(_,u) in dx.items():
        for t in ys[bisect_left(ys,s-3*S):bisect_right(ys,s+3*S)]:
            v = dy[t][1]
            if all(abs((u[j]-u[i])-(v[j]-v[i])) <= S//500
                   for j in range(5) for i in range(j)):
                pairs.append((s,t))
    left,right = Counter(s for s,t in pairs), Counter(t for s,t in pairs)
    # At the earlier of the two local issues on the fitted clock,
    # recount available competitors, including for rejected candidates.
    changed = 0
    for s,t in pairs:
        limit = min(dx[s][1][-1],dy[t][1][-1])+4*S
        visible = sum(max(dx[a][1][-1],dy[b][1][-1]) <= limit
                      for a,b in pairs if s==a or t==b)
        changed += (visible==1) != (left[s]==right[t]==1)
    print('truncated decisions changed',changed)
    ax,ay = signal(x),signal(y)
    last = [-100,-100]
    losses = []
    for s,t in pairs:
        if left[s]!=1 or right[t]!=1:
            continue
        i,u = dx[s]
        j,v = dy[t]
        k = (u[-1]-(1123*10**7 if x=='sw15_091a' and s>6444*S else 0))//10**8+40
        l = (v[-1]-cs*10**7)//10**8+40
        if k-last[0]<100 or l-last[1]<100:
            continue
        last = [k,l]
        r = lookup[i,j]
        seen.add((i,j))
        assert (k,l)==(int(r['xk']),int(r['yk']))
        flag = 2*u[2] > u[0]+u[4]
        assert flag == int(r['flag'])
        # Outside this bound the uniqueness check may need later metadata.
        if abs(v[-1]-u[-1])+3*S+S//500 >= 4*S:
            print('uncertain uniqueness horizon',i,j)
        err = []
        for a,n,p in [(ax,k,'x'),(ay,l,'y')]:
            h,z = motion(a,n)
            cue = h-log(1.25)*flag
            gain = abs(h-z)-abs(cue-z)
            for label,w in [('base',h),('target',z),('cue',cue),('gain',gain)]:
                assert isclose(w,float(r[p+label]),abs_tol=1e-10,rel_tol=0)
            err.append((abs(h-z),abs(cue-z),gain))
            for shift in (-10,10):
                b,q = motion(a,n+shift)
                if (abs(b-q)>abs(b-log(1.25)*flag-q)) != (gain>0):
                    changes[shift] += 1
        losses.append([mean(e[0] for e in err),mean(e[1] for e in err),max(e[2] for e in err)])
    scores.append(list(map(mean,zip(*losses))))
    print(day,len(pairs),len(losses),scores[-1])
assert len(seen)==len(rows)
print('overall',[(a+b+(c+d)/2)/3 for a,b,c,d in zip(*scores)],'changed',changes)
