"""Within-tag historical motion controls and timing/scale challenges."""
from argparse import ArgumentParser
from collections import Counter
from itertools import product
from math import degrees
from pathlib import Path
from random import Random
import runpy
from statistics import mean,median

bounds = runpy.run_path(str(Path(__file__).with_name("reinforcement_bounds.py")))
model = runpy.run_path(str(Path(__file__).with_name("reinforcement.py")))
f,d = bounds["f"],bounds["data"]
group, T = model["group"],model["T"]
phases = (-10,-5,0,5,10)
grid = list(product((0.5,1,2),repeat=4))
anchor = 0,(1,1,1,1)


def compute(folder,rows,quick):
    calls = d["calls"](folder)
    out = {}
    for tag,block in group(rows,lambda r:r.c.tag).items():
        s = d["tag_data"](folder,tag)
        p,h = s["p"],list(map(degrees,s["pitch"]))
        bad = f["mask"](p,h)
        indices = [c.clicks[0]//T for c in calls if c.row in f["CASES"] and c.tag==tag]
        pool = {j:f["coordinates"](p,h,j) for j in range(100,len(p)-300)
                if 0<=p[j]<=10 and bad[j+301]==bad[j-100]}
        for r in block:
            c = r.c
            record = out[c.row] = {}
            for shift in ([0] if quick else phases):
                t = c.clicks[4]//T+shift
                x = f["coordinates"](p,h,t)
                allowed = {j:v for j,v in pool.items() if abs(j-t)>600 and
                           abs(x[0]-v[0])<=2 and abs(x[1]-v[1])<=0.4 and
                           abs(x[2]-v[2])<=10 and abs(x[3]-v[3])<=10
                           and all(abs(j-b-shift)>600 for b in indices)}
                ids = [j for j in allowed if j<t]
                cap = bounds["capacity"](ids,400)
                upper = bounds["capacity"](list(allowed),400)
                print("support",tag,c.row,c.split,shift,int(0<=p[t]<=10),cap,upper,len(ids),
                      flush=True)
                if cap<5:
                    continue
                terms = [tuple(((a-b)/z)**2 for a,b,z in zip(x,allowed[j],f["SCALE"]))
                         for j in ids]
                y = p[t+200]-p[t]
                speed = x[1]*20
                for factors in ([(1,1,1,1)] if quick else grid):
                    a,b,u,v = [1/z**2 for z in factors]
                    costs = [a*g+b*k+u*m+v*n for g,k,m,n in terms]
                    key = shift,factors
                    for count in ((5,10,20) if key==anchor else (5,)):
                        if count>cap:
                            continue
                        value,chosen = bounds["optimum"](ids,400,count,costs)
                        prediction = mean(p[j+200]-p[j] for j in chosen)
                        record[key if count==5 else count] = y,prediction,speed
                        if key==anchor:
                            print("forecast",tag,c.row,count,c.split,y,prediction,speed,
                                  value,*chosen)
    return out


def describe(rows,values,name,grouped=False):
    if not rows:
        print(name,"no trials")
        return
    by_tag = group(rows,lambda r:r.c.tag)
    results,delta = [],[]
    for tag,block in by_tag.items():
        scores = []
        residuals = {0:[],1:[]}
        for r in block:
            y,p,s = values[r.c.row]
            residuals[r.c.split].append(y-p)
            z = (p,p+r.c.split,p+1,s)
            scores.append(tuple((y-v)**2 for v in z)+tuple(abs(y-v) for v in z))
        losses = tuple(map(mean,zip(*scores)))
        results.append(losses)
        if all(residuals.values()):
            delta.append(mean(residuals[1])-mean(residuals[0]))
        if grouped:
            print("date",tag,*[len(a) for a in residuals.values()],*losses)
    avg = tuple(map(mean,zip(*results)))
    print(name,len(rows),sum(r.c.split for r in rows),len(by_tag),len(delta),
          mean(delta) if delta else None,*avg,1-avg[1]/avg[0] if avg[0] else None)
    if grouped:
        for i,tag in enumerate(by_tag):
            if len(results)>1:
                a,b = list(map(mean,zip(*(results[:i]+results[i+1:]))))[:2]
                print("omit",tag,a,b,1-b/a if a else None)
        for label in (0,1):
            subset = [r for r in rows if r.c.split==label]
            describe(subset,values,"stratum-"+str(label))


def shifts(rows,common,table,draws):
    rng = Random(5572)
    labels = [r.c.split for r in rows]
    mobile = [v for v in group(range(len(rows)),lambda i:rows[i].c.rec).values()
              if len({labels[i] for i in v})>1]
    print("mobile",len(mobile),sum(map(len,mobile)),len({rows[v[0]].c.tag for v in mobile}))
    keys = [(s,g) for s in phases for g in grid]
    def make_weights(block,which):
        counts = Counter(r.c.tag for r in block)
        weights = {}
        for r in block:
            record = table[r.c.row]
            z = mean(record[key][0]-record[key][1] for key in which)
            weights[r.c.row] = (2*z-1)/(len(counts)*counts[r.c.tag])
        return [weights.get(r.c.row,0) for r in rows]
    weights = [make_weights(rows,[anchor])]
    if common:
        weights.append(make_weights(common,keys))
        scores = []
        for key in keys:
            by_tag = group(common,lambda r:r.c.tag)
            def saving(r):
                y,p,_ = table[r.c.row][key]
                return (y-p)**2-(y-p-r.c.split)**2
            scores.append(mean(mean(saving(r) for r in b) for b in by_tag.values()))
        print("common-savings",min(scores),median(scores),max(scores),
              sum(g>0 for g in scores),len(keys),mean(scores))
        assert abs(mean(scores)-sum(w*z for w,z in zip(weights[1],labels)))<1e-8
    def score(v):
        return [sum(w*z for w,z in zip(column,v)) for column in weights]
    observed = score(labels)
    tails = [1]*len(observed)
    for _ in range(draws):
        v = labels[:]
        for ids in mobile:
            step = rng.randrange(len(ids))
            for j,i in enumerate(ids):
                v[i] = labels[ids[j-step]]
        for k,value in enumerate(score(v)):
            tails[k] += int(value>=observed[k]-1e-12)
    print("savings",*observed,"tails",*tails,draws+1)


if __name__=="__main__":
    p = ArgumentParser()
    p.add_argument("data",type=Path)
    p.add_argument("--quick",action="store_true")
    args = p.parse_args()
    rows = model["collect"](args.data)
    table = compute(args.data,rows,args.quick)
    last,thin = {},[]
    for r in rows:
        if r.c.clicks[4]-last.get(r.c.tag,-100*d["SEC"])>=20*d["SEC"]:
            thin.append(r)
            last[r.c.tag] = r.c.clicks[4]
    for key in (anchor,10,20):
        values = {row:record[key] for row,record in table.items() if key in record}
        subset = [r for r in rows if r.c.row in values]
        describe(subset,values,"nominal" if key==anchor else "nearest-"+str(key),key==anchor)
        if key==anchor:
            describe([r for r in thin if r.c.row in values],values,"thin")
            if subset and not args.quick:
                common = [r for r in subset if all((s,g) in table[r.c.row]
                          for s in phases for g in grid)]
                describe(common,values,"common")
                shifts(subset,common,table,9999)
