"""Inject pulsed movements into an observed background and recompute history."""
from argparse import ArgumentParser
from collections import defaultdict
from math import sqrt
from pathlib import Path
from random import Random
import runpy
from statistics import median,mean

m = runpy.run_path(str(Path(__file__).with_name("reinforcement.py")))
d,T,group = m["events"],m["T"],m["group"]
settings = ((0,False),(1,False),(1,True),(3,False),(3,True))


def kernel(i):
    x = i/200 if i<=200 else (600-i)/400
    return x*x*(3-2*x)


def triggers(rows,labels,gated):
    accepted,last = defaultdict(list),{}
    for r,flag in zip(rows,labels):
        tag = r.c.tag
        t = r.c.clicks[4]//T
        if flag and (not gated or t-last.get(tag,-1000)>=200):
            accepted[tag].append(t)
            last[tag] = t
    return accepted


def adapt(x,p,j):
    v = [p[j],x[1]]
    for pos,k in enumerate((10,50,100)):
        v.extend([(p[j]-p[j-k])*10/k,x[3+2*pos]])
    vals = [p[q] for q in range(j-100,j+1)]
    return tuple(v+[max(vals)-min(vals)]+list(x[9:]))


def synthesize(data,rows,times,dose,check=False):
    result,high,peak = [],0,0.
    for tag,block in group(rows,lambda r:r.c.tag).items():
        original,source,records = data[tag]
        offsets = defaultdict(float)
        for t in times[tag]:
            for i in range(1,600):
                offsets[t+i] += dose*kernel(i)
        if offsets:
            peak = max(peak,max(offsets.values()))
        indices = set()
        for r in block:
            j,t = r.c.clicks[0]//T-1,r.c.clicks[4]//T
            indices.update(range(j-300,j+1))
            indices.update((t,t+200,t+300))
        p = {i:original[i]+offsets.get(i,0) for i in indices}
        if check:
            trace = list(original)
            for t in times[tag]:
                for j in range(t,min(t+601,len(trace))):
                    z = (j-t)/10
                    u = min(z/20,(60-z)/40)
                    trace[j] += dose*(3*u**2-2*u**3)
            assert all(abs(trace[i]-v)<1e-8 for i,v in p.items())
        for r in block:
            c = r.c
            j,t = c.clicks[0]//T-1,c.clicks[4]//T
            high += int(p[t]>10)
            x,prior = adapt(r.x,p,j),adapt(r.prior,p,j-200)
            y = (p[t+200]-p[t],p[t+300]-p[t],int(p[t+200]-p[t]>=3),p[j]-p[j-200])
            item = m["Event"](c,x,prior,y)
            if check:
                if dose==0:
                    assert item==r
                for back,features in ((0,x),(200,prior)):
                    expected = m["history"](trace,source,j-back,c.clicks[0]-back*T,records,
                                             features[-2],features[-1])
                    assert max(abs(a-b) for a,b in zip(expected,features))<1e-8
            result.append(item)
    assert [r.c.row for r in result]==[r.c.row for r in rows]
    return result,high,peak


def score(rows,labels,k=0):
    y = [r.y[k] for r in rows]
    x = [r.prior if k==3 else r.x for r in rows]
    blocks = group(range(len(rows)),lambda i:rows[i].c.tag)
    models,base,aug = [],[],[]
    for day,test in blocks.items():
        train = [i for i in range(len(rows)) if rows[i].c.tag!=day]
        fit = m["Model"](x,y,train,test,k==2)
        models.append(fit)
        base.append(fit.forecast([])[0])
        aug.append(fit.forecast([labels])[:2])
    loss = sum(a for a,_ in aug)
    zero = sum(mean(y[i]**2 for i in ids) for ids in blocks.values())
    speed = sum(mean((y[i]-20*x[i][4])**2 for i in ids) for ids in blocks.values())
    return (1-loss/sum(base),int(all(b>0 for _,b in aug)),int(loss<min(zero,speed)),
            (models,sum(base)))


def shifted(v,groups,rng):
    x = v[:]
    for ids in groups:
        j = rng.randrange(len(ids))
        for n,i in enumerate(ids):
            x[i] = v[ids[n-j]]
    return x


def test(rows,labels,blocks,seed,n,main):
    stats = [main]+[score(rows,labels,k) for k in (1,2,3)]
    gain,diff = main[0],main[0]-stats[3][0]
    rng = Random(seed)
    upper,contrast = 1,1
    for _ in range(n):
        v = shifted(labels,blocks,rng)
        g = [1-sum(model.forecast([v])[0] for model in ms)/base for *_,(ms,base) in stats]
        upper += int(max(g[:3])>=gain-1e-12)
        contrast += int(g[0]-g[-1]>=diff-1e-12)
    return upper,contrast


def run(args):
    rows = m["collect"](args.data)
    history = d["calls"](args.data)
    data = {}
    for tag in {r.c.tag for r in rows}:
        s = d["tag_data"](args.data,tag)
        data[tag] = s["p"],s["pitch"],[c for c in history if c.tag==tag]
    labels = [r.c.split for r in rows]
    mobile = [v for v in group(range(len(rows)),lambda i:rows[i].c.rec).values()
              if len({labels[i] for i in v})>1]
    thin,last = [],{}
    for i,r in enumerate(rows):
        if r.c.clicks[4]-last.get(r.c.tag,-100*d["SEC"])>=20*d["SEC"]:
            thin.append(i)
            last[r.c.tag] = r.c.clicks[4]
    print("original",score(rows,labels)[0],len(thin),flush=True)
    by_setting = defaultdict(list)
    rng = Random(64521)
    for it in range(args.draws):
        v = shifted(labels,mobile,rng)
        for dose,gate in settings:
            times = triggers(rows,v,gate)
            table,high,peak = synthesize(data,rows,times,dose,it==0)
            full = score(table,v)
            g,sign,rival = full[:3]
            spaced = score([table[i] for i in thin],[v[i] for i in thin])[0]
            screen = bool(g>=.02 and sign and rival and spaced>0)
            robust = screen
            if screen:
                for day in sorted(data):
                    ids = [i for i,r in enumerate(table) if r.c.tag!=day]
                    if score([table[i] for i in ids],[v[i] for i in ids])[0]<=0:
                        robust = False
                        break
            passed = False
            u,c = -1,-1
            if robust:
                u,c = test(table,v,mobile,731200+it,args.permutations,full)
                passed = max(u,c)/(args.permutations+1)<=.025
            info = (g,spaced,int(g>=.02),sign,rival,int(spaced>0),int(screen),int(robust),
                    int(passed),sum(map(len,times.values())),high,peak)
            by_setting[dose,int(gate)].append(info)
            print("sim",it,dose,int(gate),*info,u,c,flush=True)
    for key,block in by_setting.items():
        cols = list(zip(*block))
        n,z = len(block),1.959963984540054
        p = sum(cols[8])/n
        center = (p+z*z/(2*n))/(1+z*z/n)
        r = z*sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n)
        print("screen",*key,n,median(cols[0]),median(cols[1]),
              *[sum(v) for v in cols[2:9]],max(0,center-r),min(1,center+r),
              mean(cols[9]),mean(cols[10]),max(cols[11]))


if __name__=="__main__":
    p = ArgumentParser()
    p.add_argument("data",type=Path)
    p.add_argument("--draws",type=int,default=999)
    p.add_argument("--permutations",type=int,default=499)
    run(p.parse_args())
