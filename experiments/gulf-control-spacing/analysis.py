import csv
from bisect import bisect_right
from collections import defaultdict
from fractions import Fraction as F
from statistics import mean

import hashlib
from pathlib import Path


def read(name, digest):
    data = (Path(__file__).resolve().parents[1] / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Unexpected input " + name)
    return data.decode().splitlines()


ne = read("group-turns/new/encounters.csv",
    "2c92bcd37b551d386c976f36fb46df596b8368571be2ae843967b9be2df07b58")
ke = read("group-turns/known/encounters.csv",
    "f83497f2de8ebe8ef2c362d2660df09523bc133599b03c1ab36539629584cbed")
nm = read("group-turns/new/moments.csv",
    "7936b0d5ec379a57d831cf4c295647fc46398c40090a7197c6ff2a9c443c37b0")
km = read("group-turns/known/moments.csv",
    "f4b3806c159a96df591a77e53f27b032fd5aaebfd4649815b17c991d5d0ef7de")

def optimize(values,gap):
    times=sorted(t for t in values if abs(t)>=gap)
    # Prefix DP entries: maximum cardinality, sum limits, number of maxima.
    dp=[(0,F(0),F(0),1)]
    for i,t in enumerate(times):
        n,a,b,k=dp[bisect_right(times,t-gap)]
        use=(n+1,a+values[t],b+values[t],k)
        skip=dp[i]
        if use[0]==skip[0]:
            dp.append((n+1,min(use[1],skip[1]),max(use[2],skip[2]),k+skip[3]))
        else:
            dp.append(max(use,skip))
    n,a,b,k=dp[-1]
    assert n>0

    # Independent enumeration of every optimum, pruning by remaining span.
    def enumerate_sets(pool,need):
        if not need:
            yield F(0)
            return
        for t in pool:
            if t+gap*(need-1)>pool[-1]:
                break
            for tail in enumerate_sets([x for x in pool if x>=t+gap],need-1):
                yield values[t]+tail
    alternatives=list(enumerate_sets(times,n))
    assert (min(alternatives),max(alternatives),len(alternatives))==(a,b,k)
    return n,a/n,b/n,k


for panel,encs,moments in [('new',ne,nm),('known',ke,km)]:
    days={}
    for row in csv.DictReader(encs):
        stamp=float(row["clock"])
        days[row["encounter"]]=set(range(int((stamp-4080)//86400),int((stamp+4320)//86400)+1))
    groups=defaultdict(dict)
    for r in csv.DictReader(moments):
        if r["whole"]=="1":
            s,u,l=[int(r[k]) for k in ("sinking","rising","level")]
            groups[r["encounter"]][int(r["moment"])]=F(s-u,s+u+l+3)
    groups={k:v for k,v in groups.items() if 0 in v and len(v)>=6}
    scores=[v[0]-mean(x for t,x in v.items() if t) for v in groups.values()]
    print(panel,"encounters, controls, full",len(groups),sum(len(v)-1 for v in groups.values()),
          round(float(mean(scores)),7))
    for gap in [720,780]:
        table={}
        for k,v in groups.items():
            n,a,b,ways=optimize(v,gap)
            table[k]=(n,v[0]-b,v[0]-a,ways)
        n,lo,hi,count=zip(*table.values())
        print(gap,"size range, choices range",min(n),max(n),min(count),max(count))
        print("limits, cross zero, always positive, always negative",
              round(float(mean(lo)),7),round(float(mean(hi)),7),
              sum(x<0<y for x,y in zip(lo,hi)),
              sum(x>0 for x in lo),sum(y<0 for y in hi))
        print("smallest lower bound",min((round(float(v[1]),6),k) for k,v in table.items()))
        dates=set().union(*(days[k] for k in groups))
        omit=[mean(v[1] for k,v in table.items() if d not in days[k]) for d in dates]
        print("omit one day",len(dates),round(float(min(omit)),7),round(float(max(omit)),7))
    phases=[]
    for v in groups.values():
        sections=[[x for t,x in v.items() if t and (t//180)%4==j] for j in range(4)]
        if all(sections):
            phases.append([v[0]-mean(z) for z in sections])
    print("complete phases",len(phases),
          *(round(float(mean(z)),7) for z in zip(*phases)))
