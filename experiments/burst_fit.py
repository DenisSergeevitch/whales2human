"""Unit-ridge timing fits and held-out comparisons. CPython 3.13 stdlib."""
from collections import defaultdict
from math import exp,fsum,isfinite,log,log1p,sqrt,sumprod
from pathlib import Path
import runpy
import json
import sys

S = 10**6
D = S//5
KINDS = ("base","full","gapbase","gapfull","no","stale","delay")
EXTRA = ("cue","gb","gf","d3","proxy","gproxy")
NAMES = KINDS+EXTRA


def solve(mat,g):
    # Positive definite lower triangle, unpenalized intercept first.
    lower,step = [],[]
    for i,b in enumerate(g):
        row = []
        for j in range(i):
            row.append((mat[i][j]-sumprod(row,lower[j][:j]))/lower[j][j])
        v = sqrt(mat[i][i]-sumprod(row,row))
        step.append((b-sumprod(row,step))/v)
        lower.append(row+[v])
    for i in reversed(range(len(g))):
        step[i] = (step[i]-fsum(lower[j][i]*step[j] for j in range(i+1,len(g))))/lower[i][i]
    return step


def loss(z,y):
    return log1p(exp(-abs(z)))+(max(-z,0.) if y else max(z,0.))


def fit(rows):
    counts = defaultdict(lambda:[0,0])
    for x,y in rows:
        counts[x][0] += 1
        counts[x][1] += y
    n = len(next(iter(counts)))
    total,hits = map(sum,zip(*counts.values()))
    assert 0<hits<total
    sparse = [(tuple((j,v) for j,v in enumerate(x) if v),m,k) for x,(m,k) in counts.items()]
    beta = [log(hits/(total-hits))]+[0.]*(n-1)
    def objective(b,deriv):
        total = []
        if deriv:
            g = [[] for _ in b]
            a = [[0.]*(i+1) for i in range(n)]
        for x,m,k in sparse:
            z = fsum(b[j]*v for j,v in x)
            total.append(k*loss(z,1)+(m-k)*loss(z,0))
            if deriv:
                q = exp(-abs(z))
                err = k-m*q/(1+q) if z<0 else k-m+m*q/(1+q)
                weight = m*q/(1+q)**2
                for l,(i,v) in enumerate(x):
                    g[i].append(err*v)
                    for j,u in x[:l+1]:
                        a[i][j] += weight*v*u
        obj = fsum(total)+.5*sumprod(b[1:],b[1:])
        if not deriv:
            return obj
        grad = [fsum(v)-(b[j] if j else 0.) for j,v in enumerate(g)]
        for j in range(1,n):
            a[j][j] += 1.
        return obj,grad,a
    for _ in range(60):
        val,score,h = objective(beta,True)
        if max(map(abs,score))<1e-8:
            return tuple(beta)
        d = solve(h,score)
        slope = sumprod(d,score)
        assert isfinite(slope) and slope>0
        alpha = 1.
        for _ in range(40):
            nxt = [v+alpha*w for v,w in zip(beta,d)]
            if objective(nxt,False)<=val-.0001*alpha*slope+1e-11:
                beta = nxt
                break
            alpha *= .5
        else:
            raise ArithmeticError("Backtracking failed")
    raise ArithmeticError("Check gradient")


def variants(r):
    x,g = r.x,r.guess
    assert len(x)==26 and x[0]==1
    return (x[:-1],x,g[:-1],g,x[:18]+x[20:-1],x[:-1]+(r.stale,),x[:-1]+(r.delayed,))


def train(ticks):
    rows = [(variants(r),r.hit) for r in ticks]
    return {k:fit((x[j],y) for x,y in rows) for j,k in enumerate(KINDS)}


def score(r,weights):
    design = variants(r)
    losses = {k:loss(sumprod(x,weights[k]),r.hit) for k,x in zip(KINDS,design)}
    logit = sumprod(r.x[:-1],weights["full"][:-1])
    slope = weights["full"][-1]
    for k,v in (("cue",r.guess[-1]),("d3",r.delayed),("proxy",r.proxy)):
        losses[k] = loss(logit+slope*v,r.hit)
    losses["gb"] = loss(sumprod(design[2],weights["base"]),r.hit)
    losses["gf"] = loss(sumprod(design[3],weights["full"]),r.hit)
    losses["gproxy"] = loss(sumprod(r.x[:-1],weights["delay"][:-1])+weights["delay"][-1]*r.proxy,r.hit)
    assert abs(losses["cue"]-losses["full"])<=abs(slope)*int(r.x[-1]!=r.guess[-1])+1e-12
    return losses


def summary(rows,weights,bands):
    counts = bands(rows)
    scored = [score(r,weights) for r in rows]
    if not scored:
        return None
    scale = 1000/len(scored)
    base = fsum(v["base"] for v in scored)*scale
    gain = {name:scale*fsum(v["base"]-v[name] for v in scored) for name in NAMES}
    return dict(counts=counts,baseline=base,gain=gain)


def dates(lib,streams):
    yield "later",lib["LATER"]
    yield "alternate",lib["ALT"]
    for day in ("140","143"):
        files = sorted(k for k in streams if k.startswith("sw"+day))
        yield day,[n for n in files if n not in lib["OMIT"]]
        yield day+"all",files


def build(c,streams,ends,g,horizon=8*S,offset=0):
    out = {}
    for n,v in streams.items():
        b = c["tape"](v,ends.get(n,c["BIG"]),g)
        out[n] = [c["inputs"](b,t,i,horizon) for t,i in c["clocks"](b,offset)]
    return out


def evaluate(data):
    c = runpy.run_path(str(Path(__file__).with_name("burst_clocks.py")))
    lib,streams,ends,cuts = c["read"](data)
    g = cuts["none"][1][0][0]
    regimes = [("primary",g,8*S), ("short",g,8*D)]
    regimes.extend(("omit_cut",v,8*S) for v in sorted({z[1][0][0] for z in cuts.values()}-{g}))
    for mode,cut,h in regimes:
        table = build(c,streams,ends,cut,h)
        dev = [r for n in lib["DEV"] for r in table[n]]
        assert (len(dev),sum(r.hit for r in dev))==(16789,675)
        beta = train(dev)
        yield dict(mode=mode,cut=cut,weights=beta)
        def panel(key,rows):
            return dict(mode=mode,cut=cut,key=key,stats=summary(rows,beta,c["bands"]))
        for key,names in dates(lib,streams):
            yield panel(key,[r for n in names for r in table[n]])
        for panel_name,days in (("primary_mean",lib["LATER"]),("alternate_mean",lib["ALT"])):
            results = [summary(table[n],beta,c["bands"]) for n in days]
            yield dict(mode=mode,cut=cut,average=panel_name,
                       gain={k:fsum(w["gain"][k] for w in results)/len(days) for k in NAMES})
        for day,files in dates(lib,streams):
            if mode=="primary" and day.isdigit():
                for omit in files:
                    yield dict(mode=mode,omitted=omit,day=day,
                               remainder=summary([r for n in files if n!=omit for r in table[n]],beta,c["bands"]))
        for n in sorted(set(table)-set(lib["DEV"])):
            yield panel(n,table[n])


def test():
    b = fit([((1,1),1),((1,-1),0)])
    assert abs(b[0])<1e-10 and abs(2/(1+exp(b[1]))-b[1])<1e-8
    for x in (-20.,0.,20.):
        assert abs(loss(x,0)-loss(x,1)-x)<1e-13
    print("Penalized logit and binary loss checks passed")


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Require assertions and DATA or --test")
    if sys.argv[1]=="--test":
        test()
    else:
        for record in evaluate(sys.argv[1]):
            print(json.dumps(record,allow_nan=False),flush=True)
