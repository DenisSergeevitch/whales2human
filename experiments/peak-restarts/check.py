"""Independent receiver reconstruction using integer 0.01-ms ticks.

Only the printed values are inputs. Interpolation and phases are rational.
Use --compare on the private outputs created by the primary reader.
"""
import argparse
import csv
import gzip
import hashlib
from collections import Counter, defaultdict
from datetime import datetime, timezone
from decimal import Decimal
from fractions import Fraction as Q
from itertools import combinations, groupby
from pathlib import Path

PERIOD = 1000000
MOVE = int(datetime(2023,12,11,10,tzinfo=timezone.utc).timestamp())
BAND = dict(M=(600,2600,3400,15000,150), S=(800,2300,3700,15000,300),
            F=(6600,8600,9400,15000,150), B=(600,2600,3400,15000,150),
            N=(600,2600,3400,5400,150))


def tick(s):
    x = Decimal(s)*100
    assert x==int(x)
    return int(x)


def table(path):
    with gzip.open(path,"rt",encoding="utf-8-sig",newline="") as f:
        yield from csv.DictReader(f)


def key(r):
    return int(r["time"]),r["site"],Decimal(r["way"])


def minute(time):
    return (time%600-30)*100000


def unique_pairs(left,right,lag):
    # Compute the full bipartite graph once. Do not assign closest candidates.
    edges = [(i,j) for i,x in enumerate(left) for j,y in enumerate(right)
             if abs(y-x-lag)<=15000]
    a = Counter(i for i,j in edges)
    b = Counter(j for i,j in edges)
    return [(left[i],right[j]) for i,j in edges if a[i]==b[j]==1]


def project(left,right,lag):
    usable = unique_pairs(left,right,lag)
    for i,x in enumerate(left,1):
        if not 400000<=x<=5600000:
            continue
        prev = [(u,v) for u,v in usable if 50000<=x-u<=400000]
        post = [(u,v) for u,v in usable if 50000<=u-x<=400000]
        if not prev or not post:
            continue
        u,v = max(prev)
        w,y = min(post)
        if 200*abs((y-w)-(v-u))>44000+w-u:
            continue
        # Interpolate arrival time itself between the two controls.
        p = Q(v*(w-x)+y*(x-u),w-u)
        assert abs(p-x-lag)<=15000
        yield i,p


def inputs(root):
    for line in Path(__file__).with_name("input.sha256").read_text().splitlines():
        sha,f = line.split()
        assert hashlib.sha256((root/f).read_bytes()).hexdigest()==sha
    voices,delays,lists = defaultdict(list),defaultdict(list),defaultdict(lambda:defaultdict(list))
    all_marks = defaultdict(set)
    for i,r in enumerate(table(root/"voices.csv.gz"),2):
        voices[key(r)].append((i,r))
    for r in table(root/"delays.csv.gz"):
        delays[key(r)].append(r)
    for site in "AB":
        for r in table(root/f"decisive-{site}.csv.gz"):
            t,s,w = key(r)
            h = r["hydrophone"]
            marks = [tick(x) for x in r["clicks"].split()]
            lists[t,s,w][h].append(marks)
            if marks:
                all_marks[t//600,h].update(x+minute(t) for x in marks)
    groups = defaultdict(list)
    times = {}
    local = {}
    remote = defaultdict(dict)
    for k,m in lists.items():
        t,s,w = k
        if len(voices[k])!=1 or len(delays[k])!=1:
            continue
        i,row = voices[k][0]
        a = [s+str(r) for r in (1,2,3)]
        if Decimal(row["share"])>=Decimal(".30") or any(len(m[r])!=1 for r in a):
            continue
        lines = [m[r][0] for r in a]
        if any(len(y)!=int(row["clicks"]) or y!=sorted(set(y)) for y in lines):
            continue
        local[i] = list(zip(*lines))
        times[i] = t
        groups[t,s].append(i)
        for h,entries in m.items():
            if h in a or len(entries)!=1 or not delays[k][0][h]:
                continue
            remote[i][h] = (entries[0],tick(delays[k][0][h]))
    return all_marks,groups,times,local,remote


def restrictions(marks):
    observed = set()
    zones = {}
    for (f,r),v in marks.items():
        arcs = []
        series = sorted(v)
        for i,y in enumerate(series):
            for j in range(i-1,-1,-1):
                x = series[j]
                if y-x>=2970:
                    break
                if y-x>=20:
                    observed.add((f,r,x,y))
                    arcs.append((x-15,y+15))
        zones[f,r] = clipped(arcs)
    return observed,zones


def clipped(arcs):
    """Unwrap around the lower endpoint of the first short arc."""
    if not arcs:
        return (0,PERIOD)
    offset = arcs[0][0]
    lo,hi = 0,PERIOD
    for x,y in arcs:
        assert 0<=y-x<PERIOD/2
        l = (x-offset+PERIOD//2)%PERIOD-PERIOD//2
        lo,hi = max(lo,l),min(hi,l+y-x)
    if lo>hi:
        raise ValueError("Incompatible phase")
    return (lo+offset,hi+offset)


def best(arcs,region):
    """Direct membership count at each endpoint, with both ends included."""
    lo,hi = region
    candidates = {lo,hi}
    for a,b in arcs:
        for x in (a,b):
            t = lo+(x-lo)%PERIOD
            if t<=hi:
                candidates.add(t)
    return max(sum((t-a)%PERIOD<=b-a for a,b in arcs) for t in candidates)


def comparisons(groups,times,local,remote):
    pairs = {}
    projected = {}
    for rows in groups.values():
        if len(rows)<2:
            continue
        by_receiver = defaultdict(list)
        for line in rows:
            anchor = [x[0] for x in local[line]]
            for r,(marks,delay) in remote[line].items():
                for i,p in project(anchor,marks,delay):
                    by_receiver[r].append((p,line,i))
                    h = sum(abs(p-v)<=150 for v in marks)
                    k = sum(abs(p-v)<=300 for v in marks)
                    projected[line,i,r] = (p,h,k)
        for r,items in by_receiver.items():
            items.sort()
            for pos,x in enumerate(items):
                for y in items[pos+1:]:
                    if y[0]-x[0]>15000:
                        break
                    if x[1]==y[1] or y[0]-x[0]<600:
                        continue
                    (p,a,i),(q,b,j) = sorted((x,y),key=lambda v:v[1])
                    if any(abs(u-v)<6000 for u,v in zip(local[a][i-1],local[b][j-1])):
                        continue
                    pairs[a,b,i,j,r] = (p,q,projected[a,i,r][1],projected[b,j,r][1])
    return projected,pairs


def tests(pairs,positions,times,zones):
    trial,event,bounds = {},{},{}
    for mode,(lo,hi,vs,end,tol) in BAND.items():
        table_by_pair = defaultdict(dict)
        arcs = defaultdict(list)
        for (a,b,i,j,r),(p,q,_,_) in pairs.items():
            if mode=="B" and r=="B3" and times[a]<MOVE:
                continue
            g = abs(p-q)
            side = "C" if lo<=g<hi else ("W" if vs<=g<=end else None)
            if side:
                h,k = (positions[v,u,r][1+(tol==300)] for v,u in ((a,i),(b,j)))
                table_by_pair[a,b,i,j][r] = (side,h,k,p,q)
        for key,monitors in table_by_pair.items():
            t = times[key[0]]
            both = len({v[0] for v in monitors.values()})==2
            for r,(side,h,k,p,q) in monitors.items():
                trial[mode,*key,r] = (side,h,k,int(both))
                if side=="C" and mode in ("M","S"):
                    span = minute(t)+min(p,q)-tol-15,minute(t)+max(p,q)+tol+15
                    assert span[1]-span[0]<3000
                    for selected in range(int(both)+1):
                        arcs[selected,t//600,r].append((span,min(h,k)>0))
            if both:
                stat = []
                for arm in ("C","W"):
                    x = [min(h,k)>0 for side,h,k,p,q in monitors.values() if arm==side]
                    stat.extend([len(x),sum(x)])
                event[mode,*key] = tuple(stat)
        for (sel,f,r),v in arcs.items():
            items = [a for a,b in v]
            m = best(items,zones[f,r])
            raw = best(items,(0,PERIOD))
            hits = sum(b for a,b in v)
            assert hits<=m<=raw<=len(items)
            bounds[mode,sel,f,r] = len(items),m,raw,hits
    return trial,event,bounds


def mean(x):
    return sum(x,Q(0))/len(x)


def daily(events,times):
    agg = defaultdict(lambda:defaultdict(list))
    for (mode,a,b,i,j),(c,ch,w,wh) in events.items():
        night = (times[a]+4*3600)//86400
        assert times[a]%86400>=20*3600 or times[a]%86400<4*3600
        agg[mode][night].append(Q(wh,w)-Q(ch,c))
    for mode,data in sorted(agg.items()):
        x = [mean(v) for v in data.values()]
        print(mode,len(x),sum(map(len,data.values())),float(mean(x)),
              [round(float(mean(x[:i]+x[i+1:])),9) for i in range(len(x))] if len(x)>1 else [])


def verify(directory,results):
    for name,(data,fmt) in results.items():
        unseen = data.copy()
        found = 0
        for row in table(directory/(name+".csv.gz")):
            types = {"s":str,"i":int,"q":lambda s:Q(s)*100}
            values = [types[c](v) for c,v in zip(fmt,row.values(),strict=True)]
            key_len = len(next(iter(data)))
            k,v = tuple(values[:key_len]),tuple(values[key_len:])
            if k not in unseen or unseen[k]!=v:
                raise ValueError((name,k,v,unseen.get(k)))
            del unseen[k]
            found += 1
        if unseen:
            raise ValueError((name,"not in primary",len(unseen),next(iter(unseen))))
        print(name,found,"matched")


def main(root,out):
    assert best([(0,5),(5,8),(PERIOD-1,PERIOD+5)],(0,PERIOD))==3
    assert best([(10,11),(0,3)],(5,9))==0
    assert best([(PERIOD-8,PERIOD+5)],(2,3))==1
    assert unique_pairs([50],[49,49],0)==[]
    marks,groups,times,local,remote = inputs(root)
    witness,zones = restrictions(marks)
    projections,pairs = comparisons(groups,times,local,remote)
    trials,events,bounds = tests(pairs,projections,times,zones)
    print("witness, zones, projections, pairs, trials, events, bounds",
          *(len(d) for d in [witness,zones,projections,pairs,trials,events,bounds]),flush=True)
    daily(events,times)
    if out:
        verify(out,{
            "witnesses":({k:() for k in witness},"isqq"),
            "phases":({k:(b-a,) for k,(a,b) in zones.items()},"isq"),
            "pairs":(pairs,"iiiisqqii"),
            "trials":(trials,"siiiissiii"),
            "events":(events,"siiiiiiii"),
            "bounds":(bounds,"siisiiii"),
            "projections":(projections,"iisqii")})


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input",type=Path)
    p.add_argument("--compare",type=Path)
    args = p.parse_args()
    if not __debug__:
        raise SystemExit("Run without -O")
    main(args.input,args.compare)
