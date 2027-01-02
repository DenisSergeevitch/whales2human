"""Cross-check support and test pressure offsets, chronology and clock splits."""
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import floor
from pathlib import Path
from statistics import median
import json
import runpy
import sys



def checked(file,digest):
    from hashlib import sha256
    path = Path(__file__).with_name(file)
    if not __debug__ or path.is_symlink() or sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError("Check local study dependency")
    return runpy.run_path(str(path))

def audit(root):
    # Reuse only the hashed archive reader, decoded calls and #995 roster.
    src = checked("pitch_order_source.py","815c767c96f6cf9d373188ef617472b57433c77a87a1087faae73b2c40145de4")
    calls, dates = src["roster"](root, F)
    parent, accepted, *_ = src["selection"](root, Decimal)
    by_row = {c.idx:c for table in calls.values() for c in table}
    assert len(accepted)==116 and len(parent)==206
    # Rematch each focal candidate using rational clocks and a running window.
    matched = set()
    for a,b in {(v[0],v[1]) for v in parent.values()}:
        links = [(x.idx,y.idx,y.start-x.start,x.n)
                 for x in calls[a] for y in calls[b] if x.n==y.n
                 and max(map(abs,(p-q for p,q in zip(x.gaps,y.gaps))),default=0)<=F(1,500)]
        lag = sorted(d for _,_,d,n in links if n>=3)
        best = left = 0
        for right,d in enumerate(lag):
            while d-lag[left]>3:
                left+=1
            if right+1-left>best:
                best = right+1-left
                center = median(lag[left:right+1])
        assert best>=5
        edges = [(i,j) for i,j,d,_ in links if abs(d-center)<=F(3,2)]
        for i,j in edges:
            if (i,b) in parent and by_row[j].other and sum(x==i or y==j for x,y in edges)==1:
                matched.add((i,j))
    assert matched==set(accepted)
    tags = {by_row[x].tag for ij in matched for x in ij}
    p = {tag:src["numeric"](root,tag,dates[tag])[0] for tag in tags}

    @lru_cache(None)
    def means(tag,t):
        assert 11<=t<=len(p[tag])
        raw = [F(x) for x in p[tag][t-11:t]]
        return (sum(raw)-raw[0])/10,(sum(raw)-raw[-1])/10

    def rows():
        blocks = defaultdict(list)
        for (u,v),(a,b,r,k) in accepted.items():
            def look(t,j):
                return means(t, floor(10*by_row[j].start))
            g = [y-z for y,z in product(look(b,v),look(a,u))]
            blocks[(a,b,r)].append((floor((by_row[v].end+F(2,5))*10),u,k,g))
        return blocks

    nominal = rows()
    for stable in (True,False):
        for group,rr in sorted(nominal.items()):
            vals = extent(rr,stable)
            points = available(rr,stable)
            windows = local(points)
            sampled = [r for key, block in nominal.items() if key[1]==group[1]
                       for r in available(block,stable)]
            chosen = set()
            t = -10**12
            for z,i,*_ in sorted(sampled):
                if z>t+50:
                    chosen.add(i)
                    t=z
            cell_counts = lambda group: [sum(r[2:]==(k,y) for r in group)
                                         for y in (False,True) for k in ("a","i")]
            kept = [p for p in points if p[1] in chosen]
            print(json.dumps(dict(group="/".join(group),stable=stable,
                  cells=cell_counts(points), kept=cell_counts(kept), **vals,**windows)))
    # All real splits. Clocks are right-continuous. Include the last endpoint.
    end = F(1127,100)
    grid = {F(),end}
    for key in matched:
        for i in key:
            c = by_row[i]
            if c.tag[:3]=="091":
                t = c.start-(end if c.tag=="091b" else 0)
                initial = (-t)%F(1,10)
                grid.update(initial+F(q,10) for q in range(113) if initial+F(q,10)<=end)
    # At any split only calls at a grid crossing change. Memoize the
    # exact pressure differences by the two sample indices.
    @lru_cache(None)
    def gaps(a,i,b,j):
        return [v-u for v,u in product(means(b,j),means(a,i))]

    dated = [(a,b,by_row[u].start,by_row[v].start,k,u)
             for (u,v),(a,b,_,k) in accepted.items() if a[:3]=="091"]
    hist = {s:[] for s in (True,False)}
    for x in sorted(grid):
        groups = defaultdict(list)
        for a,b,ta,tb,k,idx in dated:
            i = floor(10*(ta+x-(end if a=="091b" else 0)))
            j = floor(10*(tb+x-(end if b=="091b" else 0)))
            groups[a,b,by_row[idx].rhythm].append((0,idx,k,gaps(a,i,b,j)))
        for stable in hist:
            total = fixed = 0
            radii = []
            for rr in groups.values():
                data = available(rr,stable)
                total+=len(data)
                fixed+=int(len({(k,y) for t,i,k,y in data})==4)
                peak = radius(rr,stable)
                if peak is not None:
                    radii.append(peak[0])
            hist[stable].append((total,fixed,max(radii)))
    for stable,h in hist.items():
        eligible, fixed, best = zip(*h)
        print(json.dumps(dict(april=stable, grids=len(grid), splits_full_at_zero_pressure_offset=sum(fixed),
                              allowed=[min(eligible),max(eligible)],
                              max_radius=float(max(best)), buffer=int(stable))))


def radius(rr,stable):
    # For a label select a row whose worst gap is largest and another
    # whose worst opposite gap is most negative. Offsets must work for both labels.
    groups = defaultdict(list)
    for _,_,k,g in rr:
        groups[k].append(g if stable else g[:1])
    if len(groups)<2:
        return None
    left = max(-max(map(min,values)) for values in groups.values())
    right = min(-min(map(max,values)) for values in groups.values())
    return (right-left)/2,left,right


def extent(rr,stable):
    z = radius(rr,stable)
    if z is None:
        return {}
    peak,l,r = z
    out = dict(radius=float(peak))
    for m in (0,1):
        if peak>m:
            out[str(m)] = [float(l+m),float(r-m)]
    return out


def available(rr,stable):
    points=[]
    for t,i,k,g in sorted(rr):
        if (min(g)>1 if stable else g[0]>0):
            points.append((t,i,k,True))
        if (max(g)< -1 if stable else g[0]<0):
            points.append((t,i,k,False))
    return points


def local(points):
    v = [p[3] for p in points]
    out = dict(changes=sum(a!=b for a,b in zip(v,v[1:])))
    sets = defaultdict(list)
    for t,_,k,y in points:
        sets[k,y].append(t)
    if len(sets)==4:
        for separation in (0,50):
            spans = []
            for chosen in product(*sets.values()):
                a,b,c,d = sorted(chosen)
                if not separation or min(b-a,c-b,d-c)>separation:
                    spans.append(d-a)
            out["span"+str(separation)] = [len(spans),min(spans,default=None),
                                            sum(s<=600 for s in spans)]
    return out


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Require assertions and DATA")
    audit(Path(sys.argv[1]))
