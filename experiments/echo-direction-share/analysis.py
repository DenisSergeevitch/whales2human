import csv
from collections import defaultdict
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

def parts(r):
    s, u, l = (int(r[k]) for k in ("sinking","rising","level"))
    a = (s+u)/(s+u+l+3)
    q = (s-u)/(s+u) if s+u else 0
    net = (s-u)/(s+u+l+3)
    assert abs(net-float(r["net"]))<=0.000051
    return a,q,net


for panel,encs,moments in [('new',ne,nm),('known',ke,km)]:
    source = {}
    for r in csv.DictReader(encs):
        t = float(r['clock'])
        source[r["encounter"]] = (r["deployment"],
            set(range(int((t-68*60)//86400),int((t+72*60)//86400)+1)))
    usable = defaultdict(dict)
    for r in csv.DictReader(moments):
        if r["whole"]=="1":
            usable[r["encounter"]][int(r["moment"])] = parts(r)
    records = []
    controls = empty_c = empty_b = 0
    for key,values in usable.items():
        if 0 not in values or len(values)<6:
            continue
        a,q,n = values.pop(0)
        empty_c += a==0
        results = []
        for b,p,m in values.values():
            controls += 1
            empty_b += b==0
            direction = (a+b)*(q-p)/2
            activity = (a-b)*(q+p)/2
            assert abs(n-m-direction-activity)<1e-12
            width = ((a==0)+(b==0))*(a+b)/2
            lower = (a+b)*((q if a else -1)-(p if b else 1))/2
            upper = (a+b)*((q if a else 1)-(p if b else -1))/2
            assert abs(lower-direction+width)<1e-12
            assert abs(upper-direction-width)<1e-12
            results.append((n-m,direction,activity,lower,upper))
        dep,dates = source[key]
        records.append((dep,dates,tuple(map(mean,zip(*results))),key))
    print(panel,"listed, usable, controls, unsigned call/control",
          len(source),len(records),controls,empty_c,empty_b)
    print("net direction activity lower upper")
    print(*(round(mean(v),7) for v in zip(*(r[2] for r in records))))
    print("lowest direction encounter",min((r[2][1],r[3]) for r in records))
    for kind,groups in [('deployment',{r[0] for r in records}),
                        ('date',set.union(*(r[1] for r in records)))]:
        scores = []
        for k in groups:
            left = [r for r in records if (k!=r[0] if kind=='deployment' else k not in r[1])]
            net,_,_,low,_ = map(mean,zip(*(r[2] for r in left)))
            scores.append((low-net/2,net,k))
        print(kind,len(scores),"min and max margin over half",min(scores),max(scores),
              "failures",sum(x<=0 or y<=0 for x,y,_ in scores))
