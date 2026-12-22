"""Case-control sensitivity for F02. Uses numerical arrays only."""
from argparse import ArgumentParser
from bisect import bisect_left
from itertools import product
from math import degrees,isfinite,sqrt
from pathlib import Path
import runpy
from statistics import median

d = runpy.run_path(str(Path(__file__).with_name("reinforcement_data.py")))
SCALE = (1,0.2,5,5)
CASES = (932,1784)


def mask(p,pitch):
    bad = [0]
    for x,y in zip(p,pitch):
        bad.append(bad[-1]+int(not(isfinite(x) and isfinite(y))))
    return bad


def coordinates(p,pitch,j,h=50):
    return p[j],(p[j]-p[j-h])/(h/10),pitch[j],pitch[j]-pitch[j-h]


def greedy(pool,spacing):
    chosen = []
    for value,j in sorted(pool):
        if all(abs(j-k)>=spacing for _,k in chosen):
            chosen.append((value,j))
            if len(chosen)==20:
                break
    return chosen


def evaluate(i,p,h,t,chosen,name,scales=SCALE,history=50,detail=True):
    counts,balanced = [],True
    x = coordinates(p,h,t,history)
    diffs = [(coordinates(p,h,j,history)) for _,j in chosen]
    worst = [max((abs(a-b) for a in v),default=float("inf"))
             for v,b in zip(zip(*diffs),x)]
    balanced = len(chosen)>=10 and all(a<=2*b for a,b in zip(worst,scales))
    for k in (200,300):
        observed = p[t+k]-p[t]
        deltas = [p[j+k]-p[j] for _,j in chosen]
        n = sum(v>=3 for v in deltas)
        counts.append(n)
        if detail:
            print("result",i,name,k//10,len(deltas),n,sum(v>=observed for v in deltas),
                  median(deltas) if deltas else None,int(balanced),*worst,flush=True)
    if detail:
        for (r,j),v in zip(chosen,diffs):
            print("match",i,name,j,sqrt(r),*v,p[j+200]-p[j],p[j+300]-p[j])
    return len(chosen),*counts,int(balanced)


def study(folder,case,rows,quick):
    data = d["tag_data"](folder,case.tag)
    p,h = data["p"],list(map(degrees,data["pitch"]))
    t,i = case.clicks[0]//d["STEP"],case.row
    starts = sorted(r.clicks[0] for r in rows if r.tag==case.tag)
    bad = mask(p,h)
    assert bad[t+301]==bad[t-100]
    print("index",i,case.tag,t,p[t],h[t],h[t-100],p[t+200]-p[t],p[t+300]-p[t])
    for n in (1,5,10):
        changes = [p[j+200]-p[j] for j in range(t-n,t+n+1)]
        print("jitter",i,n,min(changes),max(changes),sum(x>=3 for x in changes),len(changes))
    ids = [j for j in range(100,len(p)-300) if 0<=p[j]<=10 and abs(j-t)>600
           and bad[j+301]==bad[j-100]]
    print("pool",i,len(ids),flush=True)
    def metric(j,history):
        return tuple((a-b)**2 for a,b in zip(coordinates(p,h,j,history),
                                              coordinates(p,h,t,history)))
    terms = [metric(j,50) for j in ids]
    def rank(scales):
        a,b,c,e = [1/z**2 for z in scales]
        return [(a*u+b*v+c*w+e*x,j) for j,(u,v,w,x) in zip(ids,terms)]
    base = rank(SCALE)
    def far(j):
        a = j*d["STEP"]
        pos = bisect_left(starts,a-30*d["SEC"])
        return pos==len(starts) or starts[pos]>a+30*d["SEC"]
    for name,pool,space in (("primary",base,400),("nearby",[z for z in base
                             if abs(t-z[1])<=18000],400),
                            ("no-marks",[(r,j) for r,j in base if far(j)],400),
                            ("closer",base,100),("farther",base,600)):
        evaluate(i,p,h,t,greedy(pool,space),name)
    pool = [(sum(v/s**2 for v,s in zip(metric(j,100),SCALE)),j) for j in ids]
    evaluate(i,p,h,t,greedy(pool,400),"history10",history=100)
    trajectory = [(sum((p[j-a]-p[t-a])**2+((h[j-a]-h[t-a])/5)**2
                   for a in range(0,101,10))/11,j) for j in ids]
    evaluate(i,p,h,t,greedy(trajectory,400),"trajectory")
    if quick:
        return
    results = []
    for factors in product((0.5,1,2),repeat=4):
        scales = tuple(a*b for a,b in zip(factors,SCALE))
        selected = greedy(rank(scales),400)
        res = evaluate(i,p,h,t,selected,"scales",scales,detail=False)
        results.append(res)
        print("grid",i,*factors,*res,*[j for _,j in selected],flush=True)
    a,b,c,v = zip(*results)
    print("grid-summary",i,len(results),min(a),min(b),median(b),max(b),
          min(c),median(c),max(c),sum(v),sum(x<=2 for x in b),
          sum(n==20 and x<=2 and ok for n,x,_,ok in results))


if __name__=="__main__":
    arg = ArgumentParser()
    arg.add_argument("data",type=Path)
    arg.add_argument("--quick",action="store_true")
    args = arg.parse_args()
    rows = d["calls"](args.data)
    for i in CASES:
        case, = [r for r in rows if r.row==i]
        study(args.data,case,rows,args.quick)
