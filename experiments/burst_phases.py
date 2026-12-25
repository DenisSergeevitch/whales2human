"""Piecewise-constant forecast totals as the common clock origin varies."""
from bisect import bisect_right
from collections import defaultdict
from math import fsum,sumprod
from pathlib import Path
import runpy
import json
import sys

S = 10**6
D = S//5
BIG = 10**20
NAMES = ("clocks","hits","flag","cue_switch","any_switch","hit_switch","young_switch","older_switch",
         "full","cue","gf","gb","gapfull","gapbase")
ZERO = (0.,)*len(NAMES)


def plus(a,b,scale=1):
    return tuple(x+scale*y for x,y in zip(a,b))


def values(row,beta,loss):
    x,y,g = row.x,row.hit,row.guess
    base = loss(sumprod(x[:-1],beta["base"]),y)
    return (1,y,x[-1],int(x[-1]!=g[-1]),int(x!=g),int(x!=g)*y,int(x[19]!=g[19]),int(x[18]!=g[18]),
            base-loss(sumprod(x,beta["full"]),y),
            base-loss(sumprod(x[:-1]+g[-1:],beta["full"]),y),
            base-loss(sumprod(g,beta["full"]),y),
            base-loss(sumprod(g[:-1],beta["base"]),y),
            base-loss(sumprod(g,beta["gapfull"]),y),
            base-loss(sumprod(g[:-1],beta["gapbase"]),y))


def relevant(seq,left,right,edges):
    for k in edges:
        yield from (v+k for v in seq[bisect_right(seq,left-k):bisect_right(seq,right-k)])


def cells(b):
    for i,a in enumerate(b.own):
        start = a+S
        next_mark = b.own[i+1] if i+1<len(b.own) else BIG
        stop = min(next_mark,a+8*S,b.stop-D)
        if start>stop or start==next_mark:
            continue
        knots = set(range(start,stop,S//2))|{stop,start}
        knots.update(relevant(b.own,start,stop,(-D,8*S)))
        if i:
            center = 2*a-b.own[i-1]
            knots.update(v for v in (center-S//2,center+S//2) if start<v<stop)
        knots.update(relevant(b.own_clicks,start,stop,(0,D,4*D)))
        knots.update(relevant(b.other_clicks,start,stop,(0,D,4*D,8*S)))
        for seq in (b.other,b.guess):
            knots.update(relevant(seq,start,stop,(0,D,4*D,8*S)))
        times = sorted(knots)
        for u,v in zip(times,times[1:]):
            yield i,u,v
        if stop<next_mark:
            yield i,stop,stop


def events(c,b,beta,loss):
    """Project [u,v) to a circle and store separate corrections at exact knots."""
    out = defaultdict(lambda:[ZERO,ZERO])
    def add(m,q,v,scale):
        out[m][q] = plus(out[m][q],v,scale)
    for i,u,v in cells(b):
        exact = values(c["inputs"](b,u,i),beta,loss)
        if u==v:
            add(u%D,1,exact,1)
            continue
        mid = values(c["inputs"](b,(u+v)/2,i),beta,loss)
        a,z = u%D,v%D
        add(0,0,mid,v//D-u//D)
        add(a,0,mid,1)
        add(z,0,mid,-1)
        if exact!=mid:
            add(a,1,plus(exact,mid,-1),1)
    for m in (0,D//2):
        out[m]
    return dict(out)


def check(c,b,beta,loss,e):
    offsets = {0,.5,1,17,100000,100000.5,199999,199999.5}
    for t in sorted(e)[::max(1,len(e)//4)]:
        offsets.update((t,t+.5))
    for offset in sorted(offsets):
        v = ZERO
        for x in sorted(e):
            if x>offset:
                break
            v = plus(v,e[x][0])
            if x==offset:
                v = plus(v,e[x][1])
        direct = ZERO
        for i,m in enumerate(b.own):
            start = m+S
            end = min(m+8*S,b.stop-D)
            t = start+(offset-start)%D
            while t<=end and (i+1==len(b.own) or t<b.own[i+1]):
                direct = plus(direct,values(c["inputs"](b,t,i),beta,loss))
                t += D
        assert max(abs(j-k) for j,k in zip(direct,v))<1e-9,(offset,v,direct)


def describe(record):
    total = record[0]
    assert total>0
    rates = {k:v if i<8 else 1000*v/total for i,(k,v) in enumerate(zip(NAMES,record))}
    return rates


def sweep(items,equal):
    all_knots = sorted({t for z in items for t in z})
    level = [ZERO for z in items]
    data = defaultdict(list)
    for t,next_t in zip(all_knots,all_knots[1:]+[D]):
        at = []
        for j,z in enumerate(items):
            u,v = z.get(t,(ZERO,ZERO))
            level[j] = plus(level[j],u)
            at.append(plus(level[j],v))
        for vals,width in ((at,0),(level,next_t-t)):
            if equal:
                rates = [describe(row) for row in vals]
                d = {k:fsum(w[k] for w in rates)/(len(vals) if i>=8 else 1)
                     for i,k in enumerate(NAMES)}
            else:
                d = describe(tuple(map(fsum,zip(*vals))))
            d["difference"] = d["gf"]-d["full"]
            d["minus_eighty_percent"] = d["gf"]-.8*d["full"]
            for k,v in d.items():
                data[k].append((v,width,t))
    for k,raw in data.items():
        assert sum(w for _,w,t in raw)==D
        yield k,dict(low=min(r[0] for r in raw),high=max(r[0] for r in raw),
                     mean=fsum(x*w for x,w,t in raw)/D,negative_us=sum(w for x,w,t in raw if x<0),
                     zero=raw[0][0],half=next(x for x,w,t in raw if t==D//2 and not w))


def run(data,scores):
    folder = Path(__file__).parent
    c = runpy.run_path(str(folder/"burst_clocks.py"))
    fit = runpy.run_path(str(folder/"burst_fit.py"))
    lib,streams,ends,cuts = c["read"](data)
    g = cuts["none"][1][0][0]
    model = json.loads(Path(scores).read_text().splitlines()[0])
    assert model["mode"]=="primary" and model["cut"]==g
    beta,loss = model["weights"],fit["loss"]
    parts = {}
    for n,rows in sorted(streams.items()):
        if n in lib["DEV"]:
            continue
        b = c["tape"](rows,ends.get(n,BIG),g)
        parts[n] = events(c,b,beta,loss)
        check(c,b,beta,loss,parts[n])
        if n in lib["LATER"]+lib["ALT"]:
            yield dict(panel=n,summary=dict(sweep([parts[n]],True)))
    for k,names in fit["dates"](lib,streams):
        yield dict(panel=k,summary=dict(sweep([parts[n] for n in names],k in ("later","alternate"))))


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=3:
        raise SystemExit("Require assertions and DATA SCORES")
    for record in run(*sys.argv[1:]):
        print(json.dumps(record,allow_nan=False),flush=True)
