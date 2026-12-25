"""Compare the P-only return grids with uniform phase and simple medians.

Adapted from experiments/forecast-probes/passages/screen.py."""

import csv
from collections import Counter, defaultdict
from datetime import date
from fractions import Fraction
from hashlib import sha256
from itertools import product,accumulate
from math import log, sin, cos, tau, floor
from statistics import median
from pathlib import Path
import sys

import numpy as np
from typing import NamedTuple


SEC = 10_000_000
SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


class Call(NamedTuple):
    row: int
    rec: str
    start: int
    gaps: tuple
    identity: int
    focal: bool
    other: bool

    @property
    def known(self):
        return self.focal and self.identity != 9999

    @property
    def end(self):
        return self.start + sum(self.gaps)


def read(root):
    path = Path(root) / "S19A" / "retag.csv"
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Check S19A input version")
    days = defaultdict(lambda: defaultdict(list))
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row, r in enumerate(csv.DictReader(f), 2):
            d, m, y = r["Date"].replace("מרץ", "03").replace("מאי", "05").split("-")
            day = date(int(y), int(m), int(d))
            tag = r["Tag"]
            if int(tag[2:5]) != day.timetuple().tm_yday:
                raise ValueError(f"Inconsistent date on S19A row {row}")
            n = int(r["nClicks"])
            gaps = tuple(round(float(r[f"ICI{i}"] or 0)*SEC) for i in range(1, min(n, 41)))
            if not 3 <= n <= 41 or min(gaps) <= 0:
                gaps = ()
            identity = int(r["IDN"])
            focal = r["Whale"] == "1" and r["Focal"] == "1.0" and identity > 0
            other = r["Whale"] == "2" and r["Focal"] == "0.0" and identity == 0
            call = Call(row, r["REC"], round(float(r["TsTo"])*SEC), gaps,
                        identity, focal, other)
            days[day.isoformat()][tag].append(call)
    return days


def select(tags):
    # Rank by known wearer calls with 3+ marks, without an IPI gate.
    def rank(tag):
        return sum(c.known and bool(c.gaps) and "_" in c.rec for c in tags[tag])
    return max(sorted(tags), key=rank)


def triples(tags,chosen):
    # As in T-850 a competing same-date focal credit vetoes the row
    # even if the other tag's recording key lacks a usable suffix.
    local = [x for x in tags[chosen] if x.focal and x.gaps]
    others = [x for tag in tags if tag != chosen for x in tags[tag] if x.focal and x.gaps]
    veto = {x.row for x, y in product(local, others)
            if len(x.gaps) == len(y.gaps) and
            all(abs(u-v) < SEC//500 for u, v in zip(x.gaps, y.gaps))}
    groups = defaultdict(list)
    for c in tags[chosen]:
        if "_" in c.rec:
            groups[c.rec].append(c)
    kept = []
    for calls in groups.values():
        # Retain unknown and invalid rows in the sequence so removal
        # cannot manufacture consecutive starts.
        calls.sort(key=lambda c: (c.start, c.row))
        counts = Counter(c.start for c in calls)
        for p, a, b in zip(calls, calls[1:], calls[2:]):
            if not (p.known and a.other and b.known and p.identity == b.identity):
                continue
            if any(c.row in veto or counts[c.start] != 1 or len(c.gaps) < 2
                   or min(c.gaps[:2]) < SEC//100 for c in (p, a, b)):
                continue
            if p.end >= a.start or b.start-a.end < SEC//20:
                continue
            if max(a.start-p.start, b.start-a.start) > 30*SEC:
                continue
            kept.append((p, a, b))
    return sorted(kept, key=lambda t: (t[2].start, t[2].rec, t[2].row))


def clocks(g):
    x = list(map(Fraction,g))
    return x[0],x[-1],median(x),sum(x[:2])/2,sum(x)/len(x),sum(x)


def r(q,t):
    return t/q-floor(t/q+Fraction(1,2))


def history(p,a):
    base = []
    for c in (p,a):
        g = c.gaps
        base.extend(log(x/SEC) for x in (g[0],g[1],g[-1],median(g),sum(g)/len(g),sum(g)))
        base.extend((log(len(g)),log(max(g)/min(g))))
    base.extend([max(p.gaps)/sum(p.gaps),log((a.start-p.end)/SEC),log((a.end-p.end)/SEC)])
    F,L,M,H,U,D = clocks(p.gaps)
    for q in (F,L,M,H,U,D,2*H):
        phi = tau*float(r(q,a.end-p.end))
        base.extend((sin(phi),cos(phi)))
    return base


def cues(g,x):
    # Both original features use only fractions of A span, so neither
    # changes when a substituted A is rescaled to the observed span.
    def phases(seq):
        return [Fraction(v,sum(seq)) for v in accumulate(seq[:-1])]
    a = phases(x)
    p = phases(g)
    first = -abs(Fraction(x[0],sum(x[:2]))-Fraction(g[0],sum(g[:2])))
    full = -sum(min(abs(v-w) for v in p) for w in a)/len(a)
    return (first,full)


def advantage(g,t):
    duration = sum(g)
    U = Fraction(duration,len(g))
    distance = min(abs(t%duration-v) for v in accumulate(g,initial=0))
    return abs(r(U,t))-distance/U


def segments(g):
    # 2n ticks per input tick, so every vertex and midpoint is integral.
    n = len(g)
    D = sum(g)
    actual = [2*n*v for v in accumulate(g,initial=0)]
    even = [2*D*i for i in range(n+1)]
    knots = set()
    for grid in (actual,even):
        knots.update(grid)
        knots.update((l+r)//2 for l,r in zip(grid,grid[1:]))
    def value(t):
        return min(abs(t-x) for x in even)-min(abs(t-x) for x in actual)
    ordered = sorted(knots)
    for l,u in zip(ordered,ordered[1:]):
        lo,hi = sorted((value(l),value(u)))
        yield Fraction(lo,2*D),Fraction(hi,2*D),Fraction(u-l,2*n*D)


def geometry(g):
    # A sloped segment gives uniform probability on its image.
    # A flat segment gives a point mass, including exact ties.
    pieces = list(segments(g))
    gain = sum((l+h)*w/2 for l,h,w in pieces)
    win = sum((w if l>0 else w*h/(h-l) if h>0 else 0) for l,h,w in pieces)
    fail = sum((w if h<0 else w*l/(l-h) if l<0 else 0) for l,h,w in pieces)
    levels = sorted({v for l,h,w in pieces for v in (l,h)})
    acc = Fraction(0)
    last = levels[0]
    for x in levels:
        rate = sum(w/(h-l) for l,h,w in pieces if l<x<=h)
        if acc+rate*(x-last)>=Fraction(1,2):
            med = last+(Fraction(1,2)-acc)/rate
            break
        acc += rate*(x-last)+sum(w for l,h,w in pieces if l==h==x)
        if acc>=Fraction(1,2):
            med = x
            break
        last = x
    U = Fraction(sum(g),len(g))
    cv2 = sum((t-U)**2 for t in g)/(len(g)*U**2)
    assert gain==-cv2/4
    if len(g)==2:
        assert med==0
        if g[0]!=g[1]:
            assert win==Fraction(1,4) and fail==Fraction(1,4)+abs(g[0]-U)/(4*U)
        else:
            assert win==fail==0
    return gain,med,win


class Case(NamedTuple):
    day: str
    tag: str
    original: bool
    p: Call
    a: Call
    b: Call


def collect(root):
    for day,tags in sorted(read(root).items()):
        chosen = select(tags)
        for tag in sorted(tags):
            for p,a,b in triples(tags,tag):
                yield Case(day,tag,tag==chosen,p,a,b)


def panel(data,mode):
    keep = [c for c in data if mode=="all" or c.original==(mode=="screen")]
    total = Counter(c.day for c in keep)
    return [c for c in keep if total[c.day]>=2]


def fit(x,y,test):
    mean = x.mean(0)
    sd = x.std(0)
    sd[sd<1e-12] = 1.
    z = (x-mean)/sd
    b = np.linalg.solve(z.T@z+10*np.eye(len(mean)),z.T@(y-y.mean()))
    return y.mean()+(test-mean)@(b/sd),b[-1]/sd[-1]


def evaluate(data,k,mode):
    keep = panel(data,mode)
    pool = panel(data,"all") if mode=="extra" else keep
    def build(c):
        g = c.p.gaps[:2] if not k else c.p.gaps
        y = advantage(g,c.b.start-c.p.end)
        x = history(c.p,c.a)
        value = cues(c.p.gaps,c.a.gaps)[k]
        return [*x,*geometry(g),value,y]
    rows = {c:build(c) for c in set(keep+pool)}
    costs, misses, varying, changed = [],[],0,0
    print("panel",k,mode,len(keep),len({x.row for c in keep for x in (c.p,c.a,c.b)}))
    for d in sorted({c.day for c in keep}):
        group = [c for c in keep if c.day==d]
        varying += int(len({rows[c][-2] for c in group})>1)
        train = np.array([rows[c] for c in pool if c.day!=d],float)
        test = np.array([rows[c] for c in group],float)
        y = test[:,-1]
        def pred(cols):
            return fit(train[:,cols],train[:,-1],test[:,cols])
        base = pred(slice(None,-5))[0]
        aug,slope = pred([*range(train.shape[1]-5),train.shape[1]-2])
        geom = pred(slice(None,-2))[0]
        both = pred(slice(None,-1))[0]
        donor = []
        for i,c in enumerate(group):
            delta = [cues(c.p.gaps,q.a.gaps)[k]-rows[c][-2] for q in group if q!=c]
            changed += int(any(delta))
            donor.append(np.mean(abs(aug[i]+slope*np.array(delta,float)-y[i])))
        loss = np.c_[abs(base-y),abs(aug-y),donor,abs(np.median(train[:,-1])-y),
                     abs(y),abs(test[:,-4]-y),abs(geom-y),abs(both-y)]
        rates = [(y>0).mean(),test[:,-3].mean(),(y==0).mean(),y.mean(),test[:,-5].mean()]
        costs.append(np.r_[loss.mean(0),rates])
        print("day",d,len(y),int(sum(y>0)),*np.round(costs[-1],9))
        for i,c in enumerate(group):
            ids = (c.p.row,c.a.row,c.b.row)
            misses.append((loss[i,1]-loss[i,5],d,ids,y[i],*loss[i]))
    table = np.array(costs)
    print("mean",k,mode,len(table),varying,changed,*np.round(table.mean(0),9))
    print("worst",*max(misses))
    print("wins ties",sum(rows[c][-1]>0 for c in keep),sum(rows[c][-1]==0 for c in keep),
          "median zero",sum(rows[c][-4]==0 for c in keep))
    return table,len(keep)>=30 and varying>=5 and changed>=20


def main(root):
    data = list(collect(root))
    print("all selected additional",len(data),sum(c.original for c in data),sum(not c.original for c in data))
    print("extra dates",dict(Counter(c.day for c in data if not c.original)))
    print("gap counts",dict(Counter(len(c.p.gaps) for c in data)))
    for k in [0,1]:
        evaluate(data,k,"screen")
        more,_ = evaluate(data,k,"extra")
        primary,enough = evaluate(data,k,"all")
        refs = primary[:,[0,2,3,4,5,6]]
        gains = refs-primary[:,[1,1,1,1,1,7]]
        omit = (gains.sum(0)-gains)/(len(gains)-1)
        rng = np.random.default_rng(41922)
        draws = rng.choice(gains,(9999,len(gains))).mean(1)
        lo,hi = np.quantile(draws,[.025,.975],axis=0)
        for j,name in enumerate(("history","donor","median","zero","uniform","refit")):
            print("gain",name,*np.round([gains.mean(0)[j],lo[j],hi[j],omit[:,j].min(),
                                         omit[:,j].max()],9),"wins",sum(gains[:,j]>0))
        status = "open"
        if enough and (gains.mean(0)<=0).any():
            status = "retire"
        elif (enough and (gains.mean(0)>=.01*refs.mean(0)).all() and omit.min()>0
              and lo.min()>0 and more[:,6].mean()>more[:,7].mean()):
            status = "advance"
        print(k,status)


if __name__=="__main__":
    main(Path(sys.argv[1]))
