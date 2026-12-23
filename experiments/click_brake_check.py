"""Independent binning, delay screen and outcome check for T-1153."""
from collections import defaultdict
import csv
from decimal import Decimal
from hashlib import file_digest
from itertools import pairwise
from math import isclose, isfinite, log, log1p
from statistics import mean, pstdev
import sys

NS = 10**9
CLOCK = {'sw18_140':209346, 'sw21_215':1357005}


def regular(rows):
    return (len(rows)>=6 and rows[-1][0]-rows[0][0]>=6*NS
            and all(isfinite(r[1]) for r in rows)
            and all(NS/4<=v[0]-u[0]<=1.5*NS for u,v in pairwise(rows)))


def duplicate(a,b):
    gaps = sorted(t-u for t,*_ in a for u,*_ in b if abs(t-u)<=3*NS)
    left = 0
    for right,d in enumerate(gaps):
        while d-gaps[left]>4_000_000:
            left += 1
        size = right-left+1
        if size>=4 and 5*size>=min(len(a),len(b)):
            return True
    return False


def bend(rows):
    start,z,_ = rows[0]
    end,w,_ = rows[-1]
    t,m,_ = min(rows,key=lambda r: abs((r[0]-start)-(end-r[0])))
    return log1p(abs(m-((end-t)*z+(t-start)*w)/(end-start)))


bins = defaultdict(list)
with open(sys.argv[1],'rb') as f:
    assert file_digest(f,'sha256').hexdigest() == '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'
    f.seek(0)
    for line in f:
        if b'sw18_140' not in line and b'sw21_215' not in line:
            continue
        row,s,tag,z = line.decode().replace('"','').split()
        day,c = tag[:-1],tag[-1]
        if day not in CLOCK or c not in 'ab':
            continue
        tick = round(Decimal(s)*NS)+(CLOCK[day]*10**7 if c=='b' else 0)
        bins[day,c,tick//(10*NS)].append((tick,float(z),row))
for values in bins.values():
    values.sort()

with open(sys.argv[2]) as f:
    audit = list(csv.DictReader(f))
lookup = {(r['day'],r['order'],int(r['start'])):r for r in audit}
assert len(lookup)==len(audit)
for day in CLOCK:
    losses = defaultdict(list)
    blocks = set()
    for k in sorted({i for d,c,i in bins if d==day and i%4==0}):
        history = {c:[bins[day,c,k+i] for i in range(3)] for c in 'ab'}
        if not all(regular(v) for h in history.values() for v in h):
            continue
        if duplicate(sum(history['a'],[]),sum(history['b'],[])):
            continue
        for order in ('ab','ba'):
            a,b = order
            y = bins[day,b,k+3]
            if not regular(y):
                continue
            r = lookup.pop((day,order,k*10))
            blocks.add(k)
            assert (r['a'],r['b']) == tuple(history[c][-1][-1][2] for c in order)
            cue = pstdev(log((v[0]-u[0])/NS) for u,v in pairwise(history[a][1]))
            assert isclose(cue,float(r['cue']),abs_tol=1e-12)
            target = bend(y)
            assert isclose(target,float(r['target']),abs_tol=1e-12)
            for col in ('history','added','shifted'):
                losses[order,col].append((float(r[col])-target)**2)
    print(day,len(blocks),*[len(losses[o,'added']) for o in ('ab','ba')],
          *[mean(mean(losses[o,col]) for o in ('ab','ba')) for col in ('history','added','shifted')])
assert not lookup
