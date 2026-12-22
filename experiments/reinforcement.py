"""Does a split opening predict a deeper continuation after a tilt?"""
from argparse import ArgumentParser
from collections import Counter
from math import sqrt, sumprod
from pathlib import Path
from random import Random
import runpy
from statistics import mean

events = runpy.run_path(str(Path(__file__).with_name("reinforcement_data.py")))
group = events["group"]
from bisect import bisect_left, bisect_right
from dataclasses import dataclass
from math import degrees,isfinite

S,MS,T = events["SEC"],events["MS"],events["STEP"]


def solve(G,rhs):
    # Positive definite system, no pivoting required.
    M = [list(row)+[r] for row,r in zip(G,rhs)]
    for j,p in enumerate(M):
        assert p[j]>0
        for r in M[j+1:]:
            m = r[j]/p[j]
            for k in range(j+1,len(r)):
                r[k] -= m*p[k]
    b = [0.0]*len(rhs)
    for j in reversed(range(len(b))):
        b[j] = (M[j][-1]-sumprod(M[j][j+1:-1],b[j+1:]))/M[j][j]
    return b


def scale(vec,train,test):
    mu = sum(vec[i] for i in train)/len(train)
    s = sqrt(sum((vec[i]-mu)**2 for i in train)/len(train)) or 1
    return ([(vec[i]-mu)/s for i in train],[(vec[i]-mu)/s for i in test],s)


class Model:
    def __init__(self,x,y,train,test,clip):
        self.clip = clip
        self.train,self.test = train,test
        self.avg = sum(y[i] for i in train)/len(train)
        self.center = [y[i]-self.avg for i in train]
        self.truth = [y[i] for i in test]
        self.cols = [scale(col,train,test) for col in zip(*x)]
        self.gram = [[sumprod(a,b)+(10 if i==j else 0)
                      for j,(b,_,_) in enumerate(self.cols)]
                     for i,(a,_,_) in enumerate(self.cols)]
        self.rhs = [sumprod(a,self.center) for a,_,_ in self.cols]

    def forecast(self,extra):
        # Only the sufficient statistics of invariant history columns are cached.
        G = [row[:] for row in self.gram]
        r = self.rhs[:]
        cols = self.cols[:]
        for col in extra:
            u,v,s = scale(col,self.train,self.test)
            cross = [sumprod(a,u) for a,_,_ in cols]
            for row,t in zip(G,cross):
                row.append(t)
            G.append(cross+[sumprod(u,u)+10])
            r.append(sumprod(u,self.center))
            cols.append((u,v,s))
        b = solve(G,r)
        pred = [self.avg+sumprod(row,b)
                for row in zip(*(v for _,v,_ in cols))]
        if self.clip:
            pred = [min(1,max(0,v)) for v in pred]
        loss = sum((y-p)**2 for y,p in zip(self.truth,pred))/len(pred)
        return loss,b[-1]/cols[-1][2],pred


@dataclass(frozen=True)
class Event:
    c: object
    x: tuple
    prior: tuple
    y: tuple


def history(p,h,j,start,block,activity,span):
    x = [p[j],degrees(h[j])]
    for k in (10,50,100):
        x.extend([(p[j]-p[j-k])*10/k,degrees(h[j]-h[j-k])*10/k])
    x += [max(p[j-100:j+1])-min(p[j-100:j+1]),
          degrees(max(h[j-100:j+1])-min(h[j-100:j+1]))]
    earlier = [r for r in block if start-10*S<=r.clicks[0]<start]
    x += [sum(r.role==1 for r in earlier),sum(r.role>1 for r in earlier),activity,span]
    return tuple(x)


def collect(folder):
    all_rows = events["calls"](folder)
    indices = [c for c in all_rows if c.row in (932,1784)]
    assert len(indices)==2
    selected = []
    for tag in "sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split():
        rows = [r for r in all_rows if r.tag==tag]
        s = events["tag_data"](folder,tag)
        p,h = s["p"],s["pitch"]
        counts = Counter()
        marks = sorted((t,c.row) for c in rows for t in c.clicks)
        times = [t for t,_ in marks]
        clocks = Counter(c.clicks[4] for c in rows if len(c.clicks)>=5)
        for c in rows:
            a = c.clicks[0]
            if c.role<=1:
                counts["role"] += 1
                continue
            if any(r.rec==c.rec or (c.tag==r.tag and abs(r.clicks[0]-a)<=60*S)
                   for r in indices):
                counts["selected scene"] += 1
                continue
            if len(c.gaps)!=4 or min(c.gaps)<15*MS or max(c.gaps)>500*MS:
                counts["form"] += 1
                continue
            now = c.clicks[4]
            if clocks[now]>1 or any(i!=c.row for t in c.clicks[:5] for _,i in
                   marks[bisect_left(times,t-2*MS):bisect_right(times,min(t+2*MS,now))]):
                counts["shared"] += 1
                continue
            j,t = a//T-1,now//T
            if (j<400 or t+300>=len(p) or
                    not all(isfinite(x) for v in (p,h) for x in v[j-400:t+301])):
                counts["coverage"] += 1
                continue
            if not 0<=p[t]<=10:
                counts["depth"] += 1
                continue
            if degrees(h[j])>-5:
                counts["pitch"] += 1
                continue
            active = int(any(r.role==1 and a<=r.clicks[0]<=now for r in rows))
            x = history(p,h,j,a,rows,active,(now-a)/S)
            prior = history(p,h,j-200,a-20*S,rows,active,(now-a)/S)
            y = (p[t+200]-p[t],p[t+300]-p[t],int(p[t+200]-p[t]>=3),p[j]-p[j-200])
            selected.append(Event(c,x,prior,y))
            counts["scored"] += 1
        print("selection",tag,len(rows),dict(counts))
    return sorted(selected,key=lambda r:(r.c.tag,r.c.clicks[4]))


def fits(rows,k,details=False):
    x = [(r.prior if k==3 else r.x) for r in rows]
    y = [r.y[k] for r in rows]
    labels = [r.c.split for r in rows]
    models = []
    for tag,test in group(range(len(rows)),lambda i:rows[i].c.tag).items():
        train = [i for i in range(len(rows)) if rows[i].c.tag!=tag]
        if not train:
            continue
        model = Model(x,y,train,test,k==2)
        base,_,p = model.forecast([])
        aug,beta,q = model.forecast([labels])
        anchor = [x[i][4]*(30 if k==1 else 20) for i in test]
        if k==2:
            anchor = [int(a>=3) for a in anchor]
        zero = mean(y[i]**2 for i in test)
        trend = mean((y[i]-a)**2 for i,a in zip(test,anchor))
        models.append((model,base,aug,beta,zero,trend))
        if details:
            print("date",k,tag,len(test),sum(labels[i] for i in test),base,aug,beta,zero,trend)
            for i,b,v in zip(test,p,q):
                print("case",k,tag,rows[i].c.row,labels[i],y[i],b,v,(y[i]-b)**2,(y[i]-v)**2)
    return models


def report(rows,name,details=False):
    tags = group(rows,lambda r:r.c.tag)
    both = sum(len({r.c.split for r in block})==2 for block in tags.values())
    print(name,"coverage",len(rows),len(tags),both)
    for label in (0,1):
        block = [r for r in rows if r.c.split==label]
        print(name,"label",label,len(block),sum(r.y[2] for r in block))
    if len(tags)<2:
        return
    for k in range(4):
        _,a,b,beta,z,v = zip(*fits(rows,k,details))
        print(name,k,mean(a),mean(b),1-mean(b)/mean(a) if mean(a) else None,
              min(beta),max(beta),mean(z),mean(v),flush=True)


def rotate(rows,n):
    blocks = list(group(range(len(rows)),lambda i:rows[i].c.rec).values())
    labels = [r.c.split for r in rows]
    mobile = [v for v in blocks if len({labels[i] for i in v})>1]
    print("moving",len(mobile),sum(map(len,mobile)),len({rows[v[0]].c.tag for v in mobile}))
    cache = [fits(rows,k) for k in range(4)]
    base = [sum(a[1] for a in folds) for folds in cache]
    if min(base)<=0 or not mobile:
        print("undefined relative score or no variation")
        return
    def gains(v):
        g = [1-sum(m.forecast([v])[0] for m,*_ in folds)/b for b,folds in zip(base,cache)]
        return g+[g[0]-g[-1]]
    obs = gains(labels)
    tails = [1]*5
    corrected = 1
    rng = Random(5416)
    for j in range(n):
        v = labels[:]
        for ids in mobile:
            pos = rng.randrange(len(ids))
            for ix,i in enumerate(ids):
                v[i] = labels[ids[ix-pos]]
        sim = gains(v)
        for k,g in enumerate(sim):
            tails[k] += int(g>=obs[k]-1e-12)
        corrected += int(max(sim[:3])>=obs[0]-1e-12)
        if (j+1)%500==0:
            print("rotation",j+1,*tails,corrected,flush=True)
    print("observed",*obs)
    print("tails",*tails,corrected,n+1)


if __name__=="__main__":
    p = ArgumentParser()
    p.add_argument("data",type=Path)
    p.add_argument("--draws",type=int,default=9999)
    args = p.parse_args()
    sample = collect(args.data)
    report(sample,"primary",True)
    last,thin = {},[]
    for r in sample:
        if r.c.clicks[4]-last.get(r.c.tag,-100*S)>=20*S:
            thin.append(r)
            last[r.c.tag] = r.c.clicks[4]
    report(thin,"thin")
    report([r for r in sample if r.c.tag not in ("sw061b","sw085a")],"other-days")
    for tag in sorted({r.c.tag for r in sample}):
        report([r for r in sample if r.c.tag!=tag],"omit-"+tag)
    if args.draws:
        rotate(sample,args.draws)
