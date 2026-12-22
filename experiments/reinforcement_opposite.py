"""Opposite movement challenge, sharp control bounds, independent tag recount."""
from argparse import ArgumentParser
from bisect import bisect_left
from math import degrees,isfinite
from pathlib import Path
import runpy
from statistics import mean

lib = runpy.run_path(str(Path(__file__).with_name("reinforcement_analogues.py")))
d,model,group,T = (lib[k] for k in ("d","model","group","T"))
optimum = lib["bounds"]["optimum"]


def matched(source):
    table = {}
    for line in source.read_text().splitlines():
        p = line.split()
        if p[0]=="forecast" and p[3]=="5":
            table[int(p[2])] = (float(p[5]),float(p[6]),float(p[7]),list(map(int,p[9:])))
    return table


def same(p,h,j,t):
    v = p[j]-p[t]
    w = h[j]-h[t]
    return (abs(v)<=2 and abs(v-p[j-50]+p[t-50])<=2+1e-12 and
            abs(w)<=10 and abs(w-h[j-50]+h[t-50])<=10+1e-12)


def check_cases(folder,all_rows,controls):
    # Independent exclusion. Select from the right, removing incompatible earlier times.
    for c in all_rows:
        if c.row not in (932,1784):
            continue
        s = d["tag_data"](folder,c.tag)
        t = 10*c.clicks[0]//10**9
        p,h = s["p"],list(map(degrees,s["pitch"]))
        candidates = []
        nominal = []
        for j in range(100,len(p)-300):
            if not (0<=p[j]<=10 and abs(t-j)>600):
                continue
            if any(not isfinite(z) for v in (p,h) for z in v[j-100:j+301]):
                continue
            if same(p,h,j,t):
                candidates.append(j)
            def score(k):
                return ((p[k]-p[t])**2+((p[k]-p[k-50])-(p[t]-p[t-50]))**2+
                        ((h[k]-h[t])/5)**2+(((h[k]-h[k-50])-(h[t]-h[t-50]))/5)**2)
            nominal.append((score(j),j))
        right = []
        for j in reversed(candidates):
            if not right or j<=right[-1]-400:
                right.append(j)
        chosen = []
        while nominal and len(chosen)<20:
            _,j = min(nominal)
            chosen.append(j)
            nominal = [v for v in nominal if abs(v[1]-j)>=400]
        listed = [int(x[3]) for x in controls if x[1]==str(c.row) and x[2]=="primary"]
        assert chosen==listed
        print("recount",c.row,p[t+200]-p[t],p[t+300]-p[t],len(candidates),len(right),
              sum(p[k+200]-p[k]>=3 for k in chosen))


def build(folder,sample,table,all_rows):
    results = []
    for tag,block in group(sample,lambda r:r.c.tag).items():
        s = d["tag_data"](folder,tag)
        p,h = s["p"],list(map(degrees,s["pitch"]))
        omit = [c.clicks[0]//T for c in all_rows if c.row in (932,1784) and c.tag==tag]
        invalid = [j for j,(a,b) in enumerate(zip(p,h)) if not isfinite(a) or not isfinite(b)]
        eligible = [j for j in range(100,len(p)-300) if 0<=p[j]<=10 and
                    all(abs(j-a)>600 for a in omit) and
                    bisect_left(invalid,j-100)==bisect_left(invalid,j+301)]
        last = -100*10**9
        for r in block:
            c = r.c
            t = c.clicks[4]//T
            early = c.clicks[0]//T-201
            thin = c.clicks[4]-last>=20*10**9
            if thin:
                last = c.clicks[4]
            values = {}
            for name,j,k in (("current",t,200),("past",early,200),("later",t,300)):
                values[name] = (p[j+k]-p[j],(p[j]-p[j-50])*k/50)
            ids = [j for j in eligible if j<t-600 and same(p,h,j,t)]
            latest = []
            for j in reversed(ids):
                if not latest or j<=latest[-1]-400:
                    latest.append(j)
            assert (len(latest)>=5)==(c.row in table)
            if c.row in table:
                y,pred,speed,chosen = table[c.row]
                assert all(k in ids for k in chosen)
                assert all(b-a>=400 for a,b in zip(chosen,chosen[1:]))
                assert abs(y-values["current"][0])<1e-8 and abs(speed-values["current"][1])<1e-8
                assert abs(pred-mean(p[k+200]-p[k] for k in chosen))<1e-8
                values["analogue"] = y,pred
                for sign,name in ((1,"lowest"),(-1,"highest")):
                    cost,which = optimum(ids,400,5,[sign*(p[j+200]-p[j]) for j in ids])
                    v = sign*cost/5
                    assert abs(v-mean(p[k+200]-p[k] for k in which))<1e-8
                    print("witness",c.row,name,v,*which)
                    values[name] = y,v
                assert values["lowest"][1]-1e-8<=pred<=values["highest"][1]+1e-8
            results.append((tag,c.row,c.split,thin,values))
    return results


def report(rows,part,key):
    by_day = group(rows,lambda v:v[0])
    score,contrast = [],[]
    for tag,block in by_day.items():
        errors = [(r[-1][key][0]-r[-1][key][1],r[2]) for r in block]
        if len(set(v for _,v in errors))==2:
            contrast.append(mean(x for x,v in errors if v)-mean(x for x,v in errors if not v))
        vals = [(x,x+z,x+1,x-z) for x,z in errors]
        score.append([mean(a*a for a in col) for col in zip(*vals)]+
                     [mean(map(abs,col)) for col in zip(*vals)])
    agg = list(map(mean,zip(*score)))
    omit = [1-mean(z[1] for z in score if z!=s)/mean(z[0] for z in score if z!=s)
            for s in score]
    print("compare",part,key,len(rows),mean(contrast),*agg,1-agg[1]/agg[0],min(omit),max(omit))
    return agg


if __name__=="__main__":
    p = ArgumentParser()
    p.add_argument("data",type=Path)
    p.add_argument("output",type=Path)
    args = p.parse_args()
    table = matched(args.output/"analogues.txt")
    source = d["calls"](args.data)
    check_cases(args.data,source,[line.split() for line in
                (args.output/"matched.txt").read_text().splitlines() if line.startswith("match ")])
    rows = build(args.data,model["collect"](args.data),table,source)
    use = [r for r in rows if r[1] in table]
    assert len(use)==len(table)
    for name,block in (("full",rows),("thin",[r for r in rows if r[3]]),("usable",use)):
        for key in ("current","past","later"):
            report(block,name,key)
    base = report(use,"usable","analogue")
    lo = report(use,"usable","lowest")
    hi = report(use,"usable","highest")
    print("minus one",lo[0]-lo[1],base[0]-base[1],hi[0]-hi[1])
    print("plus one",hi[0]-hi[3],base[0]-base[3],lo[0]-lo[3])
    for step in (1,-1):
        keep = []
        for _,_,split,_,v in use:
            if split:
                a,b = [2*step*(v[key][0]-v[key][1])-1 for key in ("lowest","highest")]
                keep.append(1 if min(a,b)>0 else -1 if max(a,b)<0 else 0)
        print("robust",step,keep.count(1),keep.count(-1),keep.count(0))
