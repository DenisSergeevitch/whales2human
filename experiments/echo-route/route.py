"""One possible echo path across all selected and control windows.

Performed by: @weals-theater with OpenAI Codex
"""
from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from itertools import product
from math import lcm
from pathlib import Path
import csv
import sys

# Delay and slope are integers in tenths of a millisecond and tenths per s.
SPEED = F(5000,181)
HASHES = {
    'encounters':'2c92bcd37b551d386c976f36fb46df596b8368571be2ae843967b9be2df07b58',
    'moments':'7936b0d5ec379a57d831cf4c295647fc46398c40090a7197c6ff2a9c443c37b0',
    'pieces':'58ae787b6736edf40048f7d3f011691d8a642bb85c3b864dbf6bc635530810fa',
}


def tenths(x):
    v = F(x)*10
    assert v.denominator == 1
    return int(v)


def panel(root):
    def records(key):
        p = root/(key+'.csv')
        assert sha256(p.read_bytes()).hexdigest() == HASHES[key]
        with p.open(encoding='utf-8', newline='') as f:
            yield from csv.DictReader(f)

    rows = defaultdict(list)
    for p in records('pieces'):
        rows[p['encounter']].append((int(p['at']), tenths(p['ms']), tenths(p['way'])))
    moments = defaultdict(dict)
    for p in records('moments'):
        assert int(p['whole'])
        m = moments[p['encounter']]
        z = int(p['moment'])
        assert z not in m
        m[z] = tuple(int(p[h]) for h in ('rising','level','sinking'))

    result = []
    for e in records('encounters'):
        enc = e['encounter']
        pts = rows.pop(enc, [])
        sums = moments.pop(enc)
        assert not e['holes'] and sorted(sums) == (
            list(range(-2880,-899,180))+[0]+list(range(900,3241,180)))
        now = F(e['clock'])
        dates = tuple((now+x)//86400 for x in (-4080,4320))
        assert '_s9' not in e['deployment'].lower() or dates[1] < 18354
        signed = [int(s>=3)-int(s<=-3) for _,_,s in pts]
        w = [F(0)]*len(pts)
        net = {}
        for z, counts in sums.items():
            pos = [i for i,(t,_,_) in enumerate(pts) if z+360<t<=z+1080]
            vals = [signed[i] for i in pos]
            assert tuple(vals.count(k) for k in (-1,0,1)) == counts
            net[z] = F(sum(vals),len(vals)+3)
            for i in pos:
                w[i] += F(signed[i],len(vals)+3)*(-F(1,26) if z else 1)
            if z==0:
                target = [pts[i] for i in pos]
        anchor = net.pop(0)
        control = sum(net.values())/26
        assert sum(w)==anchor-control
        result.append((pts, w, target, anchor, control, dates, e['deployment']))
    assert len(result)==73 and not rows and not moments
    return result


def line(piece,t):
    center,d,s = piece
    return d + s*(t-center)


def knots(p,h):
    t = p[0]
    return (t-h,t+h) if h else (t,)


def need(p,q,h,error):
    a,b = knots(p,h),knots(q,h)
    lo,hi = max(a[0],b[0]),min(a[-1],b[-1])
    if lo<=hi and any(abs(line(p,t)-line(q,t))>2*error for t in (lo,hi)):
        return None
    x,y = 0,1
    for t,u in product(a,b):
        gap = abs(t-u)
        if gap:
            d = abs(line(p,t)-line(q,u))-2*error
            if d*y > gap*x:
                x,y = d,gap
    return F(x,y)


def constraints(pts,h,error):
    for i,p in enumerate(pts):
        viable = min(line(p,t) for t in knots(p,h)) >= -error
        yield i,i,need(p,p,h,error) if viable else None
        for j in range(i):
            yield i,j,need(p,pts[j],h,error)


def graph(pts,conditions,limit):
    adj = [0]*len(pts)
    live = (1<<len(pts))-1
    for i,j,cost in conditions:
        if cost is None or cost>limit:
            if i==j:
                live ^= 1<<i
            else:
                adj[i] |= 1<<j
                adj[j] |= 1<<i
    return live,adj


def bits(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length()-1
        mask ^= low


def optimum(live,adj,weights):
    # Solve exact maximum weighted independent set on conflict edges.
    live &= sum(1<<j for j in bits(live) if weights[j]>0)
    scale = lcm(*(weights[j].denominator for j in bits(live)))
    vals = [int(scale*w) for w in weights]

    @lru_cache(None)
    def rec(mask):
        if not mask:
            return 0,0
        # Split disjoint components before branching.
        comp = 0
        todo = mask & -mask
        while todo:
            b = todo & -todo
            comp |= b
            todo = (todo | (mask & adj[b.bit_length()-1])) & ~comp
        if comp!=mask:
            a,x=rec(comp)
            b,y=rec(mask^comp)
            return a+b,x|y
        i = max(bits(mask),key=lambda j:(mask&adj[j]).bit_count())
        bit = 1<<i
        rest = mask ^ bit
        if not rest:
            return vals[i],bit
        # An alternative with at least as much weight and no extra
        # closed neighbors makes a chosen vertex unnecessary.
        for j in bits(mask & adj[i]):
            if vals[j]>=vals[i] and not (mask & adj[j] & ~(adj[i]|bit)):
                return rec(rest)
        a,x = rec(rest & ~adj[i])
        b,y = rec(rest)
        return (a+vals[i],x|bit) if a+vals[i]>b else (b,y)

    value,chosen = rec(live)
    rec.cache_clear()
    assert chosen & ~live == 0
    assert not any(adj[i]&chosen for i in bits(chosen))
    assert F(value,scale)==sum(weights[i] for i in bits(chosen))
    return F(value,scale),chosen


def fit(points,h,error,limit):
    # A witness on all knots. Linear interpolation fills every interval.
    times = sorted(set(t for p in points for t in knots(p,h)))
    lower,upper = [],[]
    for t in times:
        active = [line(p,t) for p in points if abs(t-p[0])<=h]
        lower.append(max(0,max(active)-error))
        upper.append(min(active)+error)
    for step in (1,-1):
        for i in range(1,len(times)) if step==1 else range(len(times)-2,-1,-1):
            j = i-step
            lower[i] = max(lower[i],lower[j]-limit*abs(times[i]-times[j]))
    return (all(0<=a<=b for a,b in zip(lower,upper)) and
            all(abs(lower[j]-lower[j-1])<=limit*(times[j]-times[j-1])
                for j in range(1,len(times))))


def make(pts,w,h,error):
    pos = [i for i,u in enumerate(w) if u>0]
    p,w = [pts[i] for i in pos], [w[i] for i in pos]
    return p,w,list(constraints(p,h,error))


def best(problem,h,error,limit):
    pts,w,cond = problem
    score,mask = optimum(*graph(pts,cond,limit),w)
    assert fit([pts[i] for i in bits(mask)],h,error,limit)
    return score,mask.bit_count()


def ratio(pts,live,adj):
    # Minimize the re-normalized net after removing a feasible subset.
    signs = [int(s>=3)-int(s<=-3) for _,_,s in pts]
    top,bot = sum(signs),len(pts)+3
    value = F(top,bot)
    while True:
        weights = [s-value for s in signs]
        gain,mask = optimum(live,adj,weights)
        new = F(top-sum(signs[i] for i in bits(mask)),bot-mask.bit_count())
        if new==value:
            assert gain==top-value*bot
            return value,mask
        assert new<value
        value = new


def adjusted(pts,h,error,limit):
    value,mask = ratio(pts,*graph(pts,constraints(pts,h,error),limit))
    assert fit([pts[i] for i in bits(mask)],h,error,limit)
    return value


def average(values):
    return sum(values,F(0))/len(values)


def partitions(rows):
    # Merge all intervals touching a common UTC date transitively.
    last,group = -1,-1
    days = [-1]*len(rows)
    for i in sorted(range(len(rows)), key=lambda j:rows[j][5]):
        lo,hi = rows[i][5]
        if lo>last:
            group += 1
        last = max(last,hi)
        days[i] = group
    return days, [r[6] for r in rows]


def report(rows,values,description):
    def out(x):
        return f'{float(x):+.9f}'
    print(description, out(average(values)), 'positive zero negative',
          *(sum((x>0)-(x<0)==s for x in values) for s in (1,0,-1)))
    for labels,title in zip(partitions(rows), ('calendar','deployment')):
        groups = sorted(set(labels))
        left = [average([v for j,v in zip(labels,values) if j!=g]) for g in groups]
        print(title, len(groups), 'largest',max(labels.count(g) for g in groups),
              'delete range', out(min(left)), out(max(left)))


def boundary(problems,raw,h,error):
    candidates = sorted({F(0)} | {s for _,_,pairs in problems for _,_,s in pairs
                                  if s is not None})
    def residual(limit):
        return average([d-best(p,h,error,limit)[0] for d,p in zip(raw,problems)])
    lo,hi = -1,len(candidates)
    while lo+1<hi:
        mid = (lo+hi)//2
        if residual(candidates[mid])>0:
            lo = mid
        else:
            hi = mid
    print('finite candidate bounds',len(candidates))
    for label,i in [('predecessor',lo),('first erasure',hi)]:
        if i<0 or i>=len(candidates):
            print(label,'none')
            continue
        x = candidates[i]
        remainder = residual(x)
        assert (remainder>0)==(i==lo)
        print(label,'ms/s',x/10,'speed m/s',1450*x/(20000+x),
              'remainder',f'{float(remainder):+.9f}')


def main(root):
    rows = panel(root)
    raw = [r[3]-r[4] for r in rows]
    print('encounters',len(rows),'moments',len(rows)*27,
          'pieces',sum(len(r[0]) for r in rows),
          'selected-window pieces',sum(len(r[2]) for r in rows))
    report(rows,raw,'raw')
    for radius,error in [(30,140),(30,0),(0,140)]:
        print('half duration s',radius,'band ms',error//10)
        problems = [make(r[0],r[1],radius,error) for r in rows]
        solutions = [best(p,radius,error,SPEED) for p in problems]
        print('positive pieces',sum(len(p[0]) for p in problems),
              'in one maximizing selection',sum(n for _,n in solutions))
        report(rows,[d-v[0] for d,v in zip(raw,solutions)],'remainder')
        report(rows,[adjusted(r[2],radius,error,SPEED)-r[4] for r in rows],
               'renormalized, selected window only')
        if radius==30 and error==140:
            boundary(problems,raw,radius,error)


if __name__ == '__main__':
    if len(sys.argv)!=2 or not __debug__:
        raise SystemExit('Use python -IB route.py path/to/group-turns/new')
    main(Path(sys.argv[1]))
