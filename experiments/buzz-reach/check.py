"""Recount with #4606's prefix reconstruction, vector geometry and exact probabilities."""
import gzip
import hashlib
import itertools
import math
from collections import Counter
from fractions import Fraction
from pathlib import Path
import runpy
from statistics import mean
import sys

HERE = Path(__file__).resolve().parent
for pin in (HERE/"repo.sha256").read_text().splitlines():
    digest, name = pin.split()
    if hashlib.sha256((HERE.parents[1]/name).read_bytes()).hexdigest() != digest:
        raise ValueError(name)
audit = runpy.run_path(HERE.parent/"buzz-opportunity/check.py")
M = 60000


def positions(path):
    frame = runpy.run_path(HERE.parent/"tagged-course/norway/table.py")["frame"]
    with gzip.open(path,"rb") as f:
        f.seek(177151528)
        x = frame(f.read(53734898), 0, ["Deploy","datetime","Lat","Lon","depth_first"])
    result = {}
    for tag,utc,lat,lon,z in zip(*x.values()):
        if not math.isfinite(lat) or not math.isfinite(lon):
            continue
        a, b = map(math.radians,(lat,lon))
        point = (math.cos(a)*math.cos(b), math.cos(a)*math.sin(b), math.sin(a))
        result[tag[-4:],round(utc*1000)] = point,float(z)
    return result


def distance(x,y):
    central = 2*math.asin(math.dist(x[0],y[0])/2)
    return math.hypot(central*6371008.8, x[1]-y[1])


def predict(values, ys, current):
    off = [y for flag,y in zip(values,ys) if not flag]
    on = [y for flag,y in zip(values,ys) if flag]
    p = Fraction(sum(ys)+2,len(ys)+4)
    left,right = [Fraction(sum(group)+1,len(group)+2) for group in (off,on)]
    if not on or not off or left>=right:
        return p
    return right if current else left


def possible(ages, lo, hi):
    # The flag can change only at the two endpoints for each shifted buzz.
    test = {lo,hi}
    for age in ages:
        for t in (age-30000,age):
            if lo<=t<=hi:
                test.add(t)
    return sorted({any(delay<age<=delay+30000 for age in ages) for delay in test})


def options(rows, j):
    outcomes = [r[3] for r in rows[:-1]]
    return {predict(v[:-1],outcomes,v[-1])
            for v in itertools.product(*(r[j] for r in rows))}


def recount(day, minutes, events, xy):
    stats = Counter()
    dimensions = [[] for _ in range(9)]
    changed = []
    for A,B in itertools.permutations((day+"a",day+"b")):
        prior = []
        first = minutes[B][0][0]
        ends = [e for s,e,k in events[A] if k=="BUZZ"]
        for t in range(first, first+M*len(minutes[B]), M//2):
            h = [audit["history"](minutes[k],events[k],t) for k in (A,B)]
            state = audit["state"](*h,t)
            if not state:
                continue
            stats["eligible"]+=1
            if any(sum(max(0,min(s+M,t+30000)-max(s,t)) for s,z,valid in minutes[tag] if valid)
                   !=30000 for tag in (A,B)):
                continue
            y = int(any(k=="BUZZ" and t<=s<t+30000 for s,e,k in events[B]))
            stats["complete"]+=1
            last = [max(s for s,_,_ in minutes[tag] if s+M<=t) for tag in (A,B)]
            d = distance(*(xy[k,s] for k,s in zip((A,B),last)))
            ages = [t-e for e in ends if e<t]
            delays = (0,round(d/1.5),round(d/.75),120000+round(d/1.5),round(d/1.6),round(d/1.4))
            flags = [any(delay<age<=delay+30000 for age in ages) for delay in delays]
            assert flags[0] == state[2]
            fast = math.floor(max(0,d-4400)/1.6)
            extremes = possible(ages,fast, math.ceil((d+4400)/1.4))
            speeds = possible(ages,delays[-2],delays[-1])
            p, cov = state[:2]
            past = [r for r in prior if t-r[0]<=900000 and r[1]==p and
                    max(abs(c-v)/limit for c,v,limit in zip(cov,r[2],(100,100,30000,60000)))<=1]
            now = (t,p,cov,y,flags,extremes,speeds)
            ys = [r[3] for r in past]
            preds = [Fraction(sum(ys)+2,len(ys)+4)] + [
                predict([r[4][j] for r in past],ys,flag) for j,flag in enumerate(flags)]
            outer = [(v-y)**2 for v in options(past+[now],5)]
            for bucket,value in zip(dimensions,[(q-y)**2 for q in preds]+[min(outer),max(outer)]):
                bucket.append(value)
            stats["sent"] += flags[0]
            stats["late"] += flags[0] and not any(delays[1]<v<=30000 for v in ages)
            stats["late_even_fast"] += flags[0] and not any(fast<v<=30000 for v in ages)
            stats["uncertain"] += len(extremes)>1
            stats["speed_sensitive_flags"] += len(speeds)>1
            stats["has_prior"] += bool(past)
            stats["mixed_history"] += len({r[4][1] for r in past})==2
            stats["arrival_adjusts"] += preds[2]!=preds[0]
            stats["speed_can_differ_from_emission"] += options(past+[now],6)!={preds[1]}
            stats["changed"] += preds[1]!=preds[2]
            if preds[1]!=preds[2]:
                changed.append((A,B,(t-first)//1000,y,int(flags[0]),int(flags[1]),*map(str,preds[:3])))
            prior.append(now)
    print(day,*(f"{k}={v}" for k,v in stats.items()))
    for row in changed:
        print("change",*row)
    return [mean(v) for v in dimensions]


def main(path):
    m,e = audit["read"](path)
    assert not any(k=="BUZZ?" for events in e.values() for _,_,k in events)
    xy = positions(path)
    lines = (HERE/"results.txt").read_text().splitlines()
    for day in ("182","186","259"):
        results = recount(day,m,e,xy)
        point = next(x for x in lines if x.startswith(day+" ")).split()[1:]
        interval = next(x for x in lines if x.startswith("outer "+day+" ")).split()[2:]
        assert point + interval == [f"{float(value):.9f}" for value in results]
    print("Three dates, seven model errors and both outer endpoints match to nine decimals.")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
