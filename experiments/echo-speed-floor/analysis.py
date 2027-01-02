import csv
from collections import Counter
from math import hypot, sqrt

import hashlib
from pathlib import Path


def read(name, digest):
    data = (Path(__file__).resolve().parents[1] / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Unexpected input " + name)
    return data.decode().splitlines()


lines = read("echo-direction/gulf_lines.csv",
    "48ea3972e6e3f43d2cea73a8f4bc3ce3cffeded434b443c8da53b32eba935622")
sites = read("echo-direction/recorders.csv",
    "1d91d12000b7208d54bab955c36107355cd697363da8f5400e9f72c2f2e3b7a4")

depth = {r["recorder"]:float(r["hydrophone_depth_m"]) for r in csv.DictReader(sites)}
data = []
near = 0
for row in csv.DictReader(lines):
    if float(row["delay_ms"]) >= float(row["earliest_seabed_route_ms"]):
        continue
    near += 1
    if abs(sum(int(row[f"sign_{i}"]) for i in [1,2,3])) != 3:
        continue
    rec, clock = row["stretch"].rsplit("_",1)
    data.append((clock[:8], rec, float(row["start_s"]), float(row["delay_ms"]),
                 float(row["drift_ms_per_s"]), depth[rec]))
print("listed, earlier than rival, steady",len(lines)-1,near,len(data))


def floor(delay, drift, h, v):
    q = 1.5*delay/(2*h)
    u = 1.5*abs(drift)
    if u <= v*q:
        return 0
    if u > v*hypot(2,q):
        return None
    lo, hi = 0, 2*v/hypot(2,q)
    for _ in range(70):
        mid = (lo+hi)/2
        if q*sqrt(v*v-mid*mid)+2*mid >= u:
            hi = mid
        else:
            lo = mid
    root = (2*u-q*sqrt((4+q*q)*v*v-u*u))/(4+q*q)
    assert abs(root-hi)<1e-10
    return hi


def categories(group):
    return [sum(w is None for w in group),sum(w == 0 for w in group),
            sum(w is not None and 0<w<.3 for w in group),
            sum(w is not None and w>=.3 for w in group)]


# Post-score construction at zero horizontal range, faster or slower locally.
assert all(0 < 0.75*t < h for _,_,_,t,_,h in data)
print("zero-range vertical witness, maximum absolute speed",
      max(0.75*abs(u) for _,_,_,_,u,_ in data))

for v in [2,3.5]:
    values = [floor(delay,u,h,v) for _,_,_,delay,u,h in data]
    print(f"speed cap {v}, incompatible, undecided, sign only, at least 0.3")
    for label, sign in [('all',0), ('growing',1), ('shrinking',-1)]:
        print(label,*categories([w for r,w in zip(data,values) if not sign or r[4]*sign>0]))
    days = sorted({r[0] for r in data})
    shares = []
    for day in days:
        group = [w for r,w in zip(data,values) if r[0]==day]
        rest = [w for r,w in zip(data,values) if r[0]!=day]
        if v==2:
            print(day,*categories(group))
        shares.append(categories(rest)[-1]/len(rest))
    print("omit one date, fraction at least 0.3",min(shares),max(shares))
    w, r = max((w,r) for w,r in zip(values,data) if w is not None)
    print("largest floor",round(w,6),"m/s, day recorder start delay drift H",*r)
