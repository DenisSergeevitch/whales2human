"""T-2916. Frozen secondary forecast; Python >=3.10, NumPy. No raw audio."""
import csv
import hashlib
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path
from datetime import datetime, timezone

import numpy as np

BLOBS = {
    "listeners.csv": "e72ec4125d7f1e05000d53c54586f43834c3a845",
    "looks.csv": "2f447ad26d6cce6ec491db7955b5e108b8d7c28b",
    "calls.csv": "72127af568c3528761bfd7b27fd54c593b8abdef",
    "whole.csv": "6c4e59179cec570c012c2a06b19955b6f4d38caf",
}
WEEK = 604800

def load(folder):
    hs = {}
    for name, expected in BLOBS.items():
        b = (folder/name).read_bytes()
        assert hashlib.sha1(f"blob {len(b)}\0".encode()+b).hexdigest() == expected, name
        hs[name] = hashlib.sha256(b).hexdigest()
    def rows(name):
        with (folder/name).open(newline="") as f:
            yield from csv.DictReader(f)
    bad = {r["call"] for r in rows("looks.csv") if r["eye"] == "not"}
    calls = {}
    for name in ("calls.csv", "whole.csv"):
        for r in rows(name):
            k = f'{r["file"]}@{float(r["start"]):.4f}'
            assert k not in calls, k
            calls[k] = r
    counters, parts, raw = Counter(), defaultdict(list), defaultdict(set)
    for r in rows("listeners.csv"):
        counters["all_rows"] += 1
        if r["training"] != "0":
            counters["training_rows"] += 1
            continue
        w = r["what"]
        if w not in ("bout", "120 s before"):
            counters["other_test_rows"] += 1
            continue
        prefix = "bout" if w == "bout" else "lead"
        k = r["call"]
        raw[prefix].add(k)
        counters[prefix+"_rows"] += 1
        if k in bad:
            counters[prefix+"_eye_not"] += 1
            continue
        if not r["delay"]:
            counters[prefix+"_no_line"] += 1
            continue
        if r["own_ms"]:
            counters[prefix+"_own_line"] += 1
            continue
        if k not in calls:
            counters[prefix+"_unmatched"] += 1
            continue
        c = calls[k]
        t = float(c["clock"])
        if (c["deployment"] != r["deployment"] or c["kind"] != r["kind"] or
                abs(t - (120 if prefix == "lead" else 0) - float(r["moment"])) > .0011):
            counters[prefix+"_metadata_disagreement"] += 1
            continue
        try:
            d, a, s, l, b, v, q = [float(r[x]) for x in
                    ["delay","age","strength","last","before","way","quiet"]]
            g = float(c["gaps"].split()[0])
            if not all(map(math.isfinite,(d,a,s,l,b,v,q,g))) or min(a,q,g)<=0:
                raise ValueError()
        except (ValueError, IndexError):
            counters[prefix+"_invalid"] += 1
            continue
        parts[(prefix,k)].append((r["encounter"], c["deployment"], t, math.log2(g),
                                  [b, abs(b), s, l, math.log(a), d, math.log2(q)],
                                  v-b, bool(r["caller"])))
        counters[prefix+"_eligible_rows"] += 1
    groups = {"bout": [], "lead": [], "echo": []}
    for (w,k), people in sorted(parts.items()):
        target = groups[w]
        e, dep, t, g = people[0][:4]
        assert all(x[:4] == (e,dep,t,g) for x in people)
        def one(p):
            return dict(call=k, encounter=e, dep=dep, t=t, week=int(t//WEEK),
                        date=int(t//86400), gap=g, n=len(p),
                        x=np.r_[np.mean([x[4] for x in p],axis=0),math.log2(1+len(p))],
                        y=float(np.mean([x[5] for x in p])))
        target.append(one(people))
        if w == "bout" and any(p[6] for p in people):
            groups["echo"].append(one([p for p in people if p[6]]))
    for w in ("bout", "lead"):
        counters[w+"_raw_calls"] = len(raw[w])
        counters[w+"_eligible_calls"] = len(groups[w])
    return groups, dict(counters), hs

def design(rows):
    deps = sorted({r["dep"] for r in rows})
    return (np.array([np.r_[r["x"], [r["dep"]==d for d in deps]] for r in rows]),
            np.array([r["gap"] for r in rows]),
            np.array([r["week"] for r in rows]), np.array([r["t"] for r in rows]),
            np.array([r["encounter"] for r in rows]), np.array([r["date"] for r in rows]))

def folds(rows):
    X,g,w,t,e,d = design(rows)
    out = []
    for week in np.unique(w):
        te = np.flatnonzero(w==week)
        tr = np.flatnonzero((w!=week)&~np.isin(e,e[te])&(np.min(np.abs(t[:,None]-t[te]),axis=1)>86400))
        if len(tr)<20 or len(set(w[tr]))<5:
            raise ValueError("insufficient training fold")
        weight = np.array([1/sum(w[tr]==x) for x in w[tr]])
        weight /= weight.sum()
        out.append((int(week),te,tr,weight,int(sum(w!=week)-len(tr))))
    return out

def operator(X,tr,te,wt):
    mean = wt @ X[tr]
    sd = np.sqrt(wt @ ((X[tr]-mean)**2))
    sd = np.where(sd<1e-12,1,sd)
    a = np.c_[np.ones(len(tr)), (X[tr]-mean)/sd]
    b = np.c_[np.ones(len(te)), (X[te]-mean)/sd]
    penalty = np.diag([0]+[.1]*X.shape[1])
    beta = np.linalg.solve(a.T@(wt[:,None]*a)+penalty, a.T*wt)
    return b@beta, beta[-1]

class Model:
    def __init__(self,rows,gap=None):
        self.rows=rows
        self.X,self.g,self.w,self.t,self.e,self.d=design(rows)
        if gap is not None:
            self.g = gap
        self.F=folds(rows)
        self.ops=[]
        for wk,te,tr,wt,purge in self.F:
            base,_=operator(self.X,tr,te,wt)
            plus,coef=operator(np.c_[self.X,self.g],tr,te,wt)
            self.ops.append((wk,te,tr,base,plus,coef,purge))
        self.boot=np.random.default_rng(2886).integers(0,len(self.F),(1999,len(self.F)))
    def score(self,y,details=False):
        a=[]; b=[]; slopes=[]; info=[]
        for wk,te,tr,base,plus,coef,purge in self.ops:
            aa=float(np.mean(np.abs(y[te]-base@y[tr])))
            bb=float(np.mean(np.abs(y[te]-plus@y[tr])))
            a.append(aa); b.append(bb); slopes.append(float(coef@y[tr]))
            if details:
                start=datetime.fromtimestamp(wk*WEEK,timezone.utc).date().isoformat()
                info.append([start,len(te),len(tr),purge,aa,bb,aa-bb,slopes[-1]])
        v=np.array(a)-b
        largest=int(np.argmax([len(x[1]) for x in self.ops]))
        ci=np.quantile(v[self.boot].mean(1),[.025,.975])
        out=dict(baseline=float(np.mean(a)),added=float(np.mean(b)),gain=float(v.mean()),
                 ci=ci.tolist(),coef=float(np.median(slopes)),
                 without_largest=float(np.delete(v,largest).mean()) if len(v)>1 else None)
        if details: out["folds"]=info
        return out

def counts(rows):
    return dict(calls=len(rows),listeners=sum(r["n"] for r in rows),dates=len({r["date"] for r in rows}),
                weeks=len({r["week"] for r in rows}),encounters=len({r["encounter"] for r in rows}),
                deployments=len({r["dep"] for r in rows}),
                utc_dates=sorted({datetime.fromtimestamp(r["date"]*86400,timezone.utc).date().isoformat() for r in rows}))

def coverage(rows, pair=False):
    c=counts(rows)
    return c["calls"]>=(60 if pair else 100) and c["dates"]>=(12 if pair else 20) and c["weeks"]>=(8 if pair else 12)

def gates(s,p,l,rows,pairs):
    return dict(coverage=coverage(rows), paired_coverage=coverage(pairs,True), gain=s["gain"]>=.015,
                ci=s["ci"][0]>0, direction=s["coef"]<0, influence=s["without_largest"]>0,
                placebo=p["gain"]-l["gain"]>=.01)

def pair(b,l):
    common={r["call"] for r in b}&{r["call"] for r in l}
    return [r for r in b if r["call"] in common],[r for r in l if r["call"] in common]

def simulation(b,l,drop=False):
    if drop:
        wk=Counter(r["week"] for r in b)
        largest=sorted(wk,key=lambda x:(-wk[x],x))[0]
        b=[r for r in b if r["week"]!=largest]
        l=[r for r in l if r["week"]!=largest]
    p,l=pair(b,l)
    m,mp,ml=Model(b),Model(p),Model(l)
    bi={r["call"]:i for i,r in enumerate(b)}
    ix=np.array([bi[r["call"]] for r in p])
    rng=np.random.default_rng(2991)
    def z(a):
        a=np.asarray(a)
        return (a-a.mean())/(a.std() or 1)
    zg=z(m.g)
    zb=z(m.X[:,0]); zl=z(ml.X[:,0])
    _,wi=np.unique(m.w,return_inverse=True)
    _,li=np.unique(ml.w,return_inverse=True)
    result={}
    for effect in (0,.10,.20):
        hits=Counter()
        for _ in range(100):
            try:
                y=.15*zb+.05*rng.normal(size=1+max(wi))[wi]+rng.normal(0,.15,len(b))-effect*zg
                ylead=.15*zl+.05*rng.normal(size=1+max(li))[li]+rng.normal(0,.15,len(l))
                s,ps,ls=m.score(y),mp.score(y[ix]),ml.score(ylead)
                gate=gates(s,ps,ls,b,p)
                hits["pass"]+=all(gate.values())
                hits["fail_gate"]+=not all(gate.values())
                for k,v in gate.items(): hits[k]+=bool(v)
            except (ValueError, np.linalg.LinAlgError, FloatingPointError):
                hits["error"]+=1
        result[str(effect)]={"pass":hits["pass"],"fail_gate":hits["fail_gate"],"error":hits["error"],"component_passes":dict(hits)}
    return result

def run(folder):
    groups, excluded, hashes=load(folder)
    b,l=groups["bout"],groups["lead"]
    p,l=pair(b,l)
    report=dict(input_sha256=hashes,excluded=excluded,coverage={k:counts(v) for k,v in groups.items()},
                paired=counts(p))
    print(json.dumps({"preflight":report},sort_keys=True),file=sys.stderr,flush=True)
    try:
        # Simulate on design only, prior to evaluating actual y.
        report["simulation"]={"full":simulation(b,l),"drop_largest":simulation(b,l,True)}
        print(json.dumps({"simulation":report["simulation"]},sort_keys=True),file=sys.stderr,flush=True)
        y=np.array([r["y"] for r in b])
        m=Model(b)
        s=m.score(y,True)
        ps=Model(p).score(np.array([r["y"] for r in p]),True)
        ls=Model(l).score(np.array([r["y"] for r in l]),True)
        report.update(primary=s,paired_bout=ps,paired_lead=ls,gates=gates(s,ps,ls,b,p))
        report["positive"]=all(report["gates"].values())
        rng=np.random.default_rng(2890)
        dep=np.array([r["dep"] for r in b])
        clusters=[np.flatnonzero(dep==d) for d in set(sorted(dep))]
        clusters.sort(key=lambda ix:ix[0])
        gains=[]
        for i in range(199):
            g=m.g.copy()
            for ix in clusters: g[ix]=rng.permutation(g[ix])
            gains.append(Model(b,g).score(y)["gain"])
        report["shuffle"]={"movable_calls":sum(len(ix) for ix in clusters if len(ix)>1 and len(set(m.g[ix]))>1),
                           "ge_observed":int(sum(v>=s["gain"] for v in gains)),
                           "n":len(gains),"quantiles":np.quantile(gains,[.025,.5,.975]).tolist()}
        if coverage(groups["echo"]):
            report["caller_echo_sensitivity"]=Model(groups["echo"]).score(np.array([r["y"] for r in groups["echo"]]),True)
        else:
            report["caller_echo_sensitivity"]="insufficient coverage"
    except ValueError as e:
        report["error"]=str(e)
    print(json.dumps(report,sort_keys=True,indent=2,allow_nan=False))
if __name__=="__main__":
    run(Path(sys.argv[1]))
