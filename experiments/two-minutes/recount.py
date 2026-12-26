"""The planned count again, sharing no code: a dive begins 1.2 m/s before the first deep-going sample; chance from every whole-minute slide. recount.py Supplementary_data.Rdata"""
import sys
import warnings

import rdata

warnings.simplefilter("ignore")
x = rdata.read_rda(sys.argv[1])
rows = {"sw19_241a": [], "sw19_241b": []}
for t, k, z, ok in zip(x["mtab"]["datetime"], x["mtab"]["ind"].astype(str), x["mtab"]["depth_first"], x["fitBool_baseline"]):
    if k in rows:
        rows[k].append((float(t), float(z), bool(ok)))
begin = {}
for k, r in rows.items():
    r.sort()
    begin[k], start, top = [], None, 0
    for (t0, z0, _), (t1, z1, ok) in zip(r, r[1:]):
        if z0 < 10 <= z1:
            start, top = (max(t0, t1 - (z1 - 10) / 1.2), ok), 0
        top = max(top, z1)
        if start and top >= 200:
            begin[k].append(start)
            start = None
        if z1 < 10:
            start = None
late = max(r[0][0] for r in rows.values()) + 3 * 3600
stop = min(r[-1][0] for r in rows.values())
a = [t for t, ok in begin["sw19_241a"] if ok and late <= t <= stop]
b = [t for t, _ in begin["sw19_241b"]]
count = lambda s: sum(any(abs(t - u - s) <= 120 for u in b) for t in a)
null = [count(60 * k) for k in range(-40, 41) if abs(k) > 2]
print(f"{len(a)} departures, {count(0)} joint within 2 min; whole-minute slides of 3 to 40 min: mean {sum(null) / len(null):.1f}, as many or more in {sum(n >= count(0) for n in null) / len(null):.0%}")
