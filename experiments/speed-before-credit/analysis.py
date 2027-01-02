"""Pair two credit labels with two relative movement measurements."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal as D
from itertools import combinations
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[2]
ENDS = {"sw119":(33440,31580), "sw090":(36851,32480), "sw091":(31520,29540)}
FAULTS = {"sw119b":[("1021.2","1021.3"),("2819.8","2819.8")], "sw091a":[("6432","6432")]}


def check(ok,msg):
    if not ok:
        raise ValueError(msg)


def read(path,digest):
    check(hashlib.sha256(path.read_bytes()).hexdigest()==digest,path)
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


@dataclass
class Mark:
    ids: tuple
    time: tuple
    focal: int
    speed: tuple
    depth: tuple
    accel: tuple

    def differences(self):
        a,b = self.speed
        return abs(a)-abs(b),a-b,self.accel[0]-self.accel[1]


def marks(path):
    raw = read(path,"17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    context = read(ROOT/"experiments/galapagos-ocean/extensions/dominica/retag_context.csv",
                   "dbd6385981db117d575a95a392780383fd48b57b8f88bed53fe865ec57a45eda")
    links = read(ROOT/"tools/coda-pairs.csv",
                 "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b")
    faults = read(ROOT/"experiments/s19a-rows/rows.csv",
                  "cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494")
    shares = read(ROOT/"tools/shared-clicks.csv",
                  "6a8acf9fd0b114f3bc40c42ffb71ed519d95942727c7453dd05b74b033cffcc2")
    check(len(context)==len(raw)==3933,"rows")
    for i,(src,c) in enumerate(zip(raw,context),2):
        check(int(c["row"])==i and src["Tag"]==c["tag"],i)
    bad = {int(r["line"]) for r in faults}
    bad.update(int(r[k]) for r in shares if r["table"]=="S19A" for k in ("line","other_line"))
    pairs = [r for r in links if r["table"]=="S19A"]
    check(len(pairs)==461,"pairs")
    degree = Counter(int(r[k]) for r in pairs for k in ("line","other_line"))
    pool,counts = defaultdict(list),defaultdict(Counter)
    for r in pairs:
        ids = int(r["line"]),int(r["other_line"])
        rows = [raw[i-2] for i in ids]
        tags = [x["Tag"] for x in rows]
        check(tags==[r["tag"],r["other_tag"]],ids)
        day = tags[0][:-1]
        if day not in ENDS or tags != [day+"a",day+"b"]:
            continue
        tally = counts[day]
        tally["initial"] += 1
        if int(r["part"]) or any(degree[i]!=1 for i in ids):
            continue
        tally["whole_unique"] += 1
        n = int(rows[0]["nClicks"])
        if n<4 or n!=int(rows[1]["nClicks"]) or n!=int(r["together"]):
            continue
        tally["matched"] += 1
        if any(i in bad for i in ids) or any(
            D(x[f"ICI{k}"])<D(".015") for x in rows for k in range(1,n)):
            continue
        tally["clear"] += 1
        roles = [(D(x["Focal"]),x["Whale"]) for x in rows]
        focal = [i for i,(f,w) in enumerate(roles) if f==1 and w=="1"]
        if len(focal)!=1 or roles[1-focal[0]][0]!=0 or roles[1-focal[0]][1] in ("","1"):
            continue
        tally["one_credit"] += 1
        cov = [context[i-2] for i in ids]
        if any(x["dual_credit"]=="1" for x in cov):
            continue
        tally["no_dual_flag"] += 1
        times = tuple(D(x["TsTo"]) for x in rows)
        if any(x["motion"]!="ok" or not 8<=t<=end-30 or any(
               t>=D(lo) and t-7<=D(hi) for lo,hi in FAULTS.get(tag,[]))
               for x,tag,t,end in zip(cov,tags,times,ENDS[day])):
            continue
        tally["motion"] += 1
        values = [tuple(D(x[k]) for x in cov) for k in ("vertical_ms","depth_m","accel_norm_sd")]
        check(all(x.is_finite() for v in values for x in v),ids)
        pool[day].append(Mark(ids,times,focal[0],*values))
    for d in ENDS:
        print(d,dict(counts[d]),"A/B credits",sum(x.focal==0 for x in pool[d]),
              sum(x.focal==1 for x in pool[d]))
        pool[d].sort(key=lambda x:x.time)
    return pool


def decide(x,y):
    return int(x<y)-int(x>y)+1  # twice the point score


def comparisons(day, data, ceiling=120, submerged=False):
    for x,y in combinations(data,2):
        if x.focal==y.focal or not all(8<=b-a<=ceiling for a,b in zip(x.time,y.time)):
            continue
        if day=="sw091" and x.time[0]<6432<y.time[0]:
            continue
        if submerged and min(*x.depth,*y.depth)<2:
            continue
        a,b = (x,y) if x.focal==0 else (y,x)
        points = tuple(decide(i,j) for i,j in zip(a.differences(),b.differences()))
        own = abs(a.speed[0])+abs(b.speed[1])
        swapped = abs(a.speed[1])+abs(b.speed[0])
        check(decide(own,swapped)==points[0],"independent comparison")
        yield x,y,points


def extremum(pairs,sign):
    """Any valid schedule ending at a pair extends a compatible predecessor."""
    table = []
    for i,(x,y,points) in enumerate(pairs):
        earlier = [(0,0,())]
        for j in range(i):
            z = pairs[j][1]
            if all(t-u>=8 for t,u in zip(x.time,z.time)):
                earlier.append(table[j])
        n,total,used = max(earlier)
        table.append((n+1,total+sign*points[0],used+(i,)))
    n,total,used = max(table)
    check(len({m.ids for i in used for m in pairs[i][:2]})==2*n,"reused marks")
    print("  ", "min" if sign<0 else "max", f"{sign*total}/{2*n}",
          "lines", [(pairs[i][0].ids,pairs[i][1].ids) for i in used])
    return n,sign*total/(2*n)


def average(data):
    return " ".join(f"{v:.6f}" for v in map(mean,zip(*data)))


def report(pool, **selection):
    print(selection or "primary", "rates abs speed / signed speed / acceleration variability")
    results, limits = {},{}
    for d,items in pool.items():
        pairs = list(comparisons(d,items,**selection))
        if not pairs:
            print(d,"no comparisons")
            continue
        hits = [p for x,y,p in pairs]
        results[d] = tuple(mean(v)/2 for v in zip(*hits))
        print(d,"marks",len({m.ids for x,y,_ in pairs for m in (x,y)}),"comparisons",len(hits),
              "wins/ties/losses",*(sum(p[0]==n for p in hits) for n in (2,1,0)),
              average([results[d]]))
        used = {m.ids:m for x,y,_ in pairs for m in (x,y)}
        print("  post-score sign check: marks with negative speed on either file",
              sum(min(x.speed)<0 for x in used.values()), "signed vs absolute disagree",
              sum(p[0]!=p[1] for p in hits))
        low,bottom = extremum(pairs,-1)
        high,top = extremum(pairs,1)
        check(low==high,"schedule length")
        limits[d] = bottom,top
    print("equal dates",average(results.values()),"schedule limits",average(limits.values()))
    for omit in results:
        others = [r for d,r in results.items() if d!=omit]
        if others:
            print("omit",omit,average(others))


if __name__ == "__main__":
    data = marks(Path(sys.argv[1]))
    report(data)
    report(data,submerged=True)
    report(data,ceiling=30)
