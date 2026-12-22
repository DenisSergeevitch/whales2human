"""Can the design distinguish tilt toward A from a fixed category effect?"""
from bisect import bisect_left
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction as F
import json
from math import floor, sqrt
from pathlib import Path
from random import Random
import runpy
from statistics import NormalDist
import sys
from typing import NamedTuple

NORMAL = NormalDist()
CUT = NORMAL.inv_cdf(.95)
DAYS = ("119", "078", "090", "091")  # S01 chronological order


class Call(NamedTuple):
    row: int
    a: str
    b: str
    rhythm: str
    i: int
    tick: int
    named: bool
    gap: F               # B minus A depth, metres
    low: F               # extrema under independent -1 or 0 sample shifts
    high: F



def checked(file,digest):
    from hashlib import sha256
    path = Path(__file__).with_name(file)
    if not __debug__ or path.is_symlink() or sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError("Check local study dependency")
    return runpy.run_path(str(path))

def strata(calls, rhythm=True):
    groups = defaultdict(list)
    for c in calls:
        groups[c.a, c.b, c.rhythm if rhythm else ""].append(c)
    return groups


def side(c, margin=1, shift=True, offset=0):
    lo, hi = (c.low, c.high) if shift else (c.gap, c.gap)
    return int(lo+offset > margin) - int(hi+offset < -margin)


def cell(c, g):
    assert g in (-1, 1)
    return c.i + 2*(g > 0)    # a below, i below, a above, i above


def info(n):
    if not min(n):
        return F()
    return 4 / sum(F(1, count) for count in n)


def project(n):
    """Direct weighted least squares check with a possibly singular design."""
    basis = []

    def dot(u,v):
        return sum(m*x*y for m,x,y in zip(n,u,v,strict=True))

    for col in ((1,1,1,1), (0,1,0,1), (-1,-1,1,1), (F(1,2),F(-1,2),F(-1,2),F(1,2))):
        for v in basis:
            r = F(dot(v,col),dot(v,v))
            col = tuple(x-r*y for x,y in zip(col,v))
        if dot(col,col):
            basis.append(col)
    return dot(col,col)


def power(information, b=1):
    return NORMAL.cdf(b*sqrt(information) - CUT)


def report(cells):
    by_day = Counter()
    quartets = Counter()
    for key,n in cells.items():
        assert info(n) == project(n)
        d = key[0][:3]
        by_day[d] += info(n)
        quartets[d] += min(n)
    total = sum(by_day.values(), F())
    return dict(n=sum(map(sum,cells.values())), groups=len(cells),
                full=sum(min(n)>0 for n in cells.values()),
                quartets=sum(quartets.values()), info=str(total),
                p1=power(total), p05=power(total,.5),
                days=sum(v>0 for v in by_day.values()),
                by_day={d:dict(info=str(by_day[d]), quartets=quartets[d],
                               n=sum(sum(n) for k,n in cells.items() if k[0][:3]==d),
                               omit_p1=power(total-by_day[d]))
                        for d in DAYS},
                cells={"/".join(k):n for k,n in sorted(cells.items())})


def table(calls, rhythm=True, named=True, margin=1, shift=True, spaced=True):
    counts = defaultdict(lambda:[0]*4)
    last = {}
    flow = Counter()
    for c in sorted(calls, key=lambda r:(r.tick,r.row)):
        g = side(c,margin,shift)
        flow["parent"] += 1
        if named and not c.named:
            flow["unnamed"] += 1
        elif not g:
            flow["buffer"] += 1
        elif spaced and c.b in last and c.tick-last[c.b] <= 50:
            flow["spacing"] += 1
        else:
            counts[c.a,c.b,c.rhythm if rhythm else ""][cell(c,g)] += 1
            last[c.b] = c.tick
    ans = report(counts)
    ans["flow"] = dict(flow)
    assert ans["n"] + sum(flow.values()) == 2*len(calls)
    return ans


def envelope(calls, rhythm=True, margin=1, shift=True):
    """No spacing, arbitrary constant B-A depth correction per directed pair."""
    result = []
    for key, block in sorted(strata(calls,False).items()):
        # The two strict cutoffs change only at these boundaries.
        cuts = sorted({q for c in block for q in (
            margin-(c.low if shift else c.gap), -margin-(c.high if shift else c.gap))})
        offsets = [cuts[0]-1,cuts[-1]+1]+cuts+[(x+y)/2 for x,y in zip(cuts,cuts[1:])]
        values = []
        for off in offsets:
            counts = defaultdict(lambda:[0]*4)
            for c in block:
                g = side(c,margin,shift,off)
                if g:
                    counts[c.rhythm if rhythm else ""][cell(c,g)] += 1
            values.append((sum(map(info,counts.values()),F()),sum(map(min,counts.values()))))
        result.append(dict(pair="/".join(key[:2]), info=str(max(values)[0]),
                           quartets=max(v[1] for v in values)))
    upper = sum((F(v["info"]) for v in result),F())
    return dict(info=str(upper), p1=power(upper), p05=power(upper,.5),
                quartets=sum(v["quartets"] for v in result), bounds=result)


def schedule(calls, rhythm=True, margin=1, shift=True):
    """Best use of any eligible visits separated by >5s within each B.

    For multiple rhythms on a device with full cells, allow conflicts between
    rhythms. This is then only an upper bound.
    """
    devices = Counter()
    maximum,quartets = F(),0
    for (_,b,_),block in strata(calls,rhythm).items():
        visits = sorted((c.tick,cell(c,g)) for c in block if (g:=side(c,margin,shift)))
        if len(set(j for _,j in visits))<4:
            continue
        devices[b] += 1
        ticks = [t for t,_ in visits]
        states = [{(0,0,0,0)}]
        for j,(t,k) in enumerate(visits):
            previous = bisect_left(ticks,t-50,hi=j)
            take = {tuple(v+(i==k) for i,v in enumerate(n)) for n in states[previous]}
            states.append(states[-1] | take)
        maximum += max(map(info,states[-1]))
        quartets += max(map(min,states[-1]))
    return dict(info=str(maximum), p1=power(maximum), p05=power(maximum,.5),
                quartets=quartets, exact=all(v==1 for v in devices.values()))


def test():
    from itertools import product
    for n in product(range(5),repeat=4):
        assert info(n)==project(n)
    assert abs(power(0)-.05)<1e-14
    assert info((3,3,3,3))==3
    demo = [Call(i,"119a","119b","R",i%2,t,True,F(g),F(g),F(g))
            for i,(t,g) in enumerate(zip((0,50,101,152),(-2,-2,2,2)))]
    assert table(demo)["n"]==3 and schedule(demo)["info"]=="0"
    demo[0]=demo[0]._replace(tick=-1)
    assert table(demo)["n"]==4 and schedule(demo)["info"]=="1"
    assert side(demo[2],offset=-1)==0
    assert side(demo[2]._replace(low=F(1)))==0
    assert envelope(demo)["info"]=="1"
    assert envelope([v._replace(gap=F(1)) for v in demo],shift=False,margin=0)["info"]=="0"
    # Independent Gaussian cell means with arbitrary nonzero additive terms.
    rng = Random(213490)
    size = 30000
    n = (2,4,8,7)
    for b in (0,.5,1.):
        wins = 0
        for _ in range(size):
            z = []
            for j,count in enumerate(n):
                c,g = j%2, 2*(j//2)-1
                mu = 2.3-.7*c+.4*g + b*(c-.5)*g
                z.append(mu+rng.gauss(0,1)/sqrt(count))
            wins += (z[3]-z[2]-z[1]+z[0])/2*sqrt(info(n))>CUT
        p = power(info(n),b)
        assert abs(wins/size-p) < 5*sqrt(p*(1-p)/size)
        print(json.dumps(dict(b=b,theory=p,trials=size,wins=wins)))


def inputs(root):
    reader = checked("pitch_order_source.py","815c767c96f6cf9d373188ef617472b57433c77a87a1087faae73b2c40145de4")
    read = reader["selection"]
    original = read(root,Decimal)
    assert original == read(root,float)
    parent, pairs, flow, _ = original
    assert len(parent)==206 and len(pairs)==116
    assert len({x for pair in pairs for x in pair})==232
    tags = {t for v in pairs.values() for t in v[:2]}
    assert len(tags)==8
    groups,days = reader["roster"](root,Decimal)
    by_line = {c.idx:c for values in groups.values() for c in values}
    codes = defaultdict(set)
    for j,d in enumerate(reader["rows"](root,"S19A/retagged.csv"),2):
        c = by_line[j]
        if c.valid and c.tag in tags:
            codes[c.tag].add(d["IDN"].strip())
    def valid_id(k):
        return len(k)==1 and all(v.isdigit() and int(v)>0 and int(v)!=9999 for v in k)
    names = {t:next(iter(v)) for t,v in codes.items() if valid_id(v)}
    pressure = {t:reader["numeric"](root,t,days[t])[0] for t in tags}
    print(json.dumps(dict(parent=flow, tags_with_id=len(names),
                          distinct_wearers=len(set(names.values())))))

    def readings(k,shifts):
        c = by_line[k]
        ix = floor(10*(c.start+shifts.get(c.tag,0)))
        v = pressure[c.tag]
        if not 11<=ix<=len(v):
            raise ValueError("Missing depth history")
        return [sum(map(F,v[ix-10-j:ix-j]))/10 for j in (0,1)]

    def frame(shifts):
        result = []
        for (u,v),(a,b,rhythm,label) in pairs.items():
            assert by_line[u].tag==a and by_line[v].tag==b
            assert by_line[u].valid and by_line[v].other and days[a]==days[b]
            a_depth,b_depth = readings(u,shifts),readings(v,shifts)
            tick = floor(10*by_line[v].end)+4
            named = a in names and b in names and int(names[a])!=int(names[b])
            result.append(Call(u,a,b,rhythm,int(label=="i"),tick,named,
                               b_depth[0]-a_depth[0], min(b_depth)-max(a_depth),
                               max(b_depth)-min(a_depth)))
        return result

    return frame


def run(root):
    load = inputs(root)
    def emit(view,ans):
        print(json.dumps(dict(view=view,**ans),allow_nan=False))
    calls = load({})
    assert sum(c.i for c in calls)==48
    for ids in (True,False):
        label = "ids" if ids else "any"
        rows = [c for c in calls if c.named or not ids]
        for rhythm in (True,False):
            group = "rhythm" if rhythm else "pair"
            for m,shift in ((1,True),(1,False),(0,False)):
                suffix = f"{label}_{group}_{m}_{int(shift)}"
                for gap in (True,False):
                    name = ("spaced_" if gap else "all_")+suffix
                    emit(name,table(calls,rhythm,ids,m,shift,gap))
                emit("best_"+suffix,schedule(rows,rhythm,m,shift))
                emit("bias_"+suffix,envelope(rows,rhythm,m,shift))
    emit("no_april",table([c for c in calls if c.a[:3]!="091"]))
    for tag,d in (("091a","11.27"),("091b","-11.27")):
        alt = load({tag:Decimal(d)})
        changed = sum(side(u)!=side(v) for u,v in zip(calls,alt,strict=True))
        emit(tag,dict(changed=changed,**table(alt)))
        emit(tag+"_all",table(alt,spaced=False))


if __name__ == "__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Use Python with assertions and DATA or --test")
    if sys.argv[1]=="--test":
        test()
    else:
        run(Path(sys.argv[1]))
