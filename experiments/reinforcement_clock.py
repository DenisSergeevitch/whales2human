"""F02 first-signal clocks and paired calibration. See reinforcement-clock.md."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
from dataclasses import replace
from math import sqrt
from pathlib import Path
from random import Random
import runpy
from statistics import median,mean

cal = runpy.run_path(str(Path(__file__).with_name("reinforcement_calibration.py")))
m,d,T,group = cal["m"],cal["d"],cal["T"],cal["group"]
score,shifted = cal["score"],cal["shifted"]


def clock(rows,labels,mode):
    last,openings,possible = {},[],[]
    for r,z in zip(rows,labels):
        tag = r.c.tag
        t = r.c.clicks[4]//T
        available = int(t-last.get(tag,-1000)>=200)
        possible.append(available)
        openings.append(available*z)
        if z and (mode==2 or available):
            last[tag] = t
    return openings,possible


def split(rows):
    v = [r.c.split for r in rows]
    mobile = [ids for ids in group(range(len(rows)),lambda i:rows[i].c.rec).values()
              if len({v[i] for i in ids})>1]
    thin,last = [],{}
    for i,r in enumerate(rows):
        if r.c.clicks[4]-last.get(r.c.tag,-100*d["SEC"])>=20*d["SEC"]:
            thin.append(i)
            last[r.c.tag] = r.c.clicks[4]
    return v,mobile,thin


def subset(rows,z,ids):
    return score([rows[i] for i in ids],[z[i] for i in ids])[0]


def gains(cache,z):
    return [1-sum(model.forecast([z])[0] for model in ms)/base for ms,base in cache]


def permutation(rows,raw,modes,blocks,seed,n,cache):
    original = [gains(cache,clock(rows,raw,k)[0]) for k in modes]
    tails = [[1,1] for _ in modes]
    rng = Random(seed)
    for _ in range(n):
        labels = shifted(raw,blocks,rng)
        draws = [gains(cache,clock(rows,labels,k)[0]) for k in modes]
        peak = max(max(s[:3]) for s in draws)
        contrast = max(s[0]-s[3] for s in draws)
        for t,g in zip(tails,original):
            t[0] += int(peak>=g[0]-1e-12)
            t[1] += int(contrast>=g[0]-g[3]-1e-12)
    return tails


def real(rows,n):
    raw,mobile,thin = split(rows)
    tags = sorted({r.c.tag for r in rows})
    for mode in (1,2):
        z,prior = clock(rows,raw,mode)
        print("count",mode,sum(z),dict(Counter(r.c.tag for r,v in zip(rows,z) if v)))
        stats = [score(rows,z,k) for k in range(4)]
        print("real",mode,*[s[0] for s in stats],*stats[0][1:3])
        main = stats[0][-1][0]
        for model in main:
            base,_,p = model.forecast([])
            risk,slope,q = model.forecast([z])
            print("fold",mode,rows[model.test[0]].c.tag,base,risk,slope)
            for i,a,b in zip(model.test,p,q):
                r = rows[i]
                print("trial",mode,r.c.row,raw[i],prior[i],z[i],r.y[0],a,b)
        controlled = [replace(r,x=r.x+(v,h)) for r,v,h in zip(rows,raw,prior)]
        print("adjusted",mode,*score(controlled,z)[:3])
        print("thin",mode,subset(rows,z,thin))
        print("other-days",mode,subset(rows,z,[i for i,r in enumerate(rows)
                                              if r.c.tag not in ("sw061b","sw085a")]))
        for tag in tags:
            print("drop",mode,tag,subset(rows,z,[i for i,r in enumerate(rows) if r.c.tag!=tag]))
    if n:
        print("joint",permutation(rows,raw,(1,2),mobile,5416,n,[s[3] for s in stats]),n+1)


def paired(args,rows,mode):
    previous = {}
    for line in args.reference.read_text().splitlines():
        p = line.split()
        if p[0]=="sim" and (p[3]=="1" or p[2]=="0"):
            previous[int(p[1]),int(p[2])] = (int(p[12]),*map(float,p[13:16]))
    raw,mobile,thin = split(rows)
    history = d["calls"](args.data)
    data = {}
    for tag in {r.c.tag for r in rows}:
        s = d["tag_data"](args.data,tag)
        data[tag] = s["p"],s["pitch"],[c for c in history if c.tag==tag]
    values = defaultdict(list)
    rng = Random(64521)
    for it in range(args.draws):
        v = shifted(raw,mobile,rng)
        z,_ = clock(rows,v,mode)
        times = cal["triggers"](rows,z,False)
        if mode==1:
            assert times==cal["triggers"](rows,v,True)
        for dose in (0,1,3):
            table,high,peak = cal["synthesize"](data,rows,times,dose,it==0)
            old,count,bad,priorpeak = previous[it,dose]
            if mode==1:
                assert high==bad and abs(peak-priorpeak)<1e-7
                if dose:
                    assert count==sum(z)
            main = score(table,z)
            g,sign,rival = main[:3]
            spaced = subset(table,z,thin)
            screen = bool(g>=.02 and sign and rival and spaced>0)
            robust = screen and all(subset(table,z,[i for i,r in enumerate(table) if
                                 r.c.tag!=tag])>0 for tag in sorted(data))
            passed = False
            u,c = -1,-1
            if robust:
                cache = [main[3]]+[score(table,z,k)[3] for k in (1,2,3)]
                u,c = permutation(table,v,(mode,),mobile,731200+it,args.permutations,cache)[0]
                passed = max(u,c)/(args.permutations+1)<=.025
            info = (g,spaced,int(g>=.02),int(sign),int(rival),int(spaced>0),int(screen),
                    int(robust),int(passed),sum(z),high,peak,int(passed and not old),
                    int(old and not passed))
            values[dose].append(info)
            print("paired",it,dose,mode,*info,u,c,flush=True)
    for dose,block in values.items():
        cols = list(zip(*block))
        n,z = len(block),1.959963984540054
        p = sum(cols[8])/n
        center = (p+z*z/(2*n))/(1+z*z/n)
        r = z*sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n)
        print("clock",mode,dose,n,median(cols[0]),median(cols[1]),
              *[sum(v) for v in cols[2:9]],max(0,center-r),min(1,center+r),
              mean(cols[9]),mean(cols[10]),max(cols[11]),
              *((sum(cols[12]),sum(cols[13])) if mode==1 else ("na","na")))


if __name__=="__main__":
    p = ArgumentParser()
    p.add_argument("data",type=Path)
    p.add_argument("--draws",type=int,default=999)
    p.add_argument("--permutations",type=int,default=499)
    p.add_argument("--shifts",type=int,default=9999)
    p.add_argument("--mode",type=int,choices=(0,1,2),default=0)
    p.add_argument("--reference",type=Path,default=Path("output/descent/calibration.txt"))
    args = p.parse_args()
    sample = m["collect"](args.data)
    if args.mode:
        paired(args,sample,args.mode)
    else:
        real(sample,args.shifts)
