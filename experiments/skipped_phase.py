"""Test phase predictions against rotated errors and unpaired history controls."""
from collections import defaultdict, Counter
from pathlib import Path
from statistics import median, mean
import sys
import csv
sys.path.insert(0,str(Path(__file__).parent.resolve()))
import skipped as core
from skipped_score import enrich

D,M,O=map(Path,sys.argv[1:])
blocks={v[0].rec:{z.uid:z for z in v} for v in core.read(D,M)}
trials=enrich(O/"primary"/"forecast.csv",blocks)
rows=[]
for rec,block in blocks.items():
    byrole=defaultdict(list)
    for z in block.values():
        byrole[z.role].append(z)
    for role,series in byrole.items():
        for i in range(2,len(series)-1):
            u,v,a,b=series[i-2:i+2]
            if not all(z.good for z in (u,v,a,b)):
                continue
            p,q=v.t-u.t,a.t-v.t
            period=(p+q)/2
            if min(p,q)<core.S or max(p,q)>8*core.S or abs(p-q)>period*.25:
                continue
            ratio=(b.t-a.t)/period
            r=dict(source=a.src,day=a.day,rec=rec,a=a.uid,role=role,ratio=ratio,kind=core.classify(ratio))
            if 1.5<=ratio<2.5:
                r["bin"]=sum(ratio>=k for k in (1.7,1.9,2.1,2.3))
            if i+2<len(series) and series[i+2].good:
                r["next_error"]=(series[i+2].t-b.t)/period-1
            rows.append(r)
core.save(O/"primary"/"single.csv",rows)
print("A-only triples, conditional on a return",len(rows))
for src in ("S19A","S04"):
    group=[r for r in rows if r["source"]==src]
    print(src,len(group),Counter(r["kind"] for r in group))
    for day in ["all"]+sorted({r["day"] for r in group}):
        bins=Counter(r["bin"] for r in group if "bin" in r and day in ("all",r["day"]))
        if bins:
            print(day,[bins[i] for i in range(5)])
key={(r["rec"],r["a"]) for r in trials if r["status"]=="score" and r["exposure"]=="skip"}
ordinary={(r["rec"],r["a"]) for r in trials if r["status"]=="score" and r["exposure"]=="on"}
for name,sample in [("nine",[r for r in rows if (r["rec"],r["a"]) in key]),
                    ("on-time",[r for r in rows if (r["rec"],r["a"]) in ordinary]),
                    ("other-skip",[r for r in rows if r["kind"]=="skip" and (r["rec"],r["a"]) not in key])]:
    pairs=[(r["ratio"]-(1 if name=="on-time" else 2),r["next_error"]) for r in sample if "next_error" in r]
    n=len(pairs)
    if not n:
        print(name,"no complete cases")
        continue
    wins=[sum(abs(y)<abs(pairs[(i+k)%n][0]+y) for i,(_,y) in enumerate(pairs)) for k in range(n)]
    print(name,n,"updated wins",wins[0],"cyclic mismatches mean (min,max)",mean(wins[1:]) if n>1 else None,
          (min(wins[1:]),max(wins[1:])) if n>1 else None,"median |error| old,updated",
          median(abs(x+y) for x,y in pairs),median(abs(y) for x,y in pairs))
    if name=="nine":
        # Enumerate exactly, counting assignments with all nine wins by subset dynamic programming.
        from functools import lru_cache
        from math import factorial
        @lru_cache(None)
        def allwins(mask):
            i=mask.bit_count()
            if i==n:
                return 1
            y=pairs[i][1]
            return sum(allwins(mask | (1<<j)) for j,(x,_) in enumerate(pairs)
                       if not mask & (1<<j) and abs(y)<abs(x+y))
        print("all-win assignments",allwins(0),factorial(n))
