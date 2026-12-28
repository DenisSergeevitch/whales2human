"""Re-enumerate with the repository's XDR reader and millisecond lookups.
Fit independently using augmented least squares, then check future mutation.
"""
import csv, json, sys, hashlib
from pathlib import Path
from statistics import mean, pstdev
from collections import Counter
import math
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from buzz_rdx import read_table
import score

def recount(data,repair):
    raw=read_table(Path(data))
    assert hashlib.sha256(Path(repair).read_bytes()).hexdigest()==score.REFSHA
    rows={}
    for i,tag in enumerate(raw["tag"]):
        mark={k:v[i] for k,v in raw.items()}
        mark["stamp"]=round(float(mark["datetime"])*1000)
        mark["buzz"]=float(mark["BUZZ_pres"])
        mark["ok"]=mark["baseline"]==1 and all(math.isfinite(mark[k]) for k in ("depth_first","fluken")) and mark["fluken"]>=0 and all(mark[k] in (0,1) for k in score.FLAGS)
        rows.setdefault(str(tag),{})[mark["stamp"]]=mark
    # row positions, not R row labels
    fixes=Counter()
    for rec in csv.DictReader(open(repair,newline="")):
        if int(rec["add_starts_per_row"])<=0: continue
        for i in range(int(rec["first_row"])-1,int(rec["last_row"])):
            tag=str(raw["tag"][i]); stamp=round(float(raw["datetime"][i])*1000)
            assert tag==rec["deployment"] and rows[tag][stamp]["buzz"]==0
            rows[tag][stamp]["buzz"]=1.; fixes[tag]+=1
    assert fixes=={"sw19_244a":140,"sw19_255b":117}
    cases=[]
    tags=[("sw19_241a","sw19_241b"),("sw19_244a","sw19_245a"),
          ("sw19_255b","sw19_255c"),("sw19_259a","sw19_259b")]
    for pair,(a,b) in enumerate(tags):
        for at,bt in ((a,b),(b,a)):
            A,B=rows[at],rows[bt]; akeys=sorted(A)
            for t in sorted(B):
                bmarks=[B.get(t-i*60000) for i in range(6,-1,-1)]
                if any(m is None or not m["ok"] for m in bmarks): continue
                loc=[v for v in akeys if t-180000<v<=t-120000]
                if not loc: continue
                q=max(loc); amarks=[A.get(q+i*60000) for i in range(-5,2)]
                if any(m is None or not m["ok"] for m in amarks): continue
                aa=[m["buzz"] for m in amarks[:-1]]; ba=[m["buzz"] for m in bmarks[:-1]]
                if any(v not in (0,1) for v in aa+ba): continue
                if min(bmarks[-1]["depth_first"],amarks[-1]["depth_first"])<100: continue
                k=int(sum(aa))
                if not 2<=k<=4: continue
                positive=[i for i,buzz in enumerate(reversed(aa)) if buzz==1]
                adj=sum(v*w for v,w in zip(aa,aa[1:]))
                af=[math.log1p(q["fluken"]) for q in amarks[:-1]]
                bf=[math.log1p(q["fluken"]) for q in bmarks[:-1]]
                bdp=[q["depth_first"] for q in bmarks]; adp=[q["depth_first"] for q in amarks]
                own=[bf[-1],mean(bf),pstdev(bf),bdp[-1]-bdp[-4],bdp[-1]-bdp[0],bdp[-1],sum(ba),ba[-1]]
                own.extend(bmarks[-2][k] for k in ("DW_2h","UPAS_2h","TS"))
                x=own+[af[-1],mean(af),pstdev(af),adp[-1],adp[-1]-adp[-4],adp[-1]-adp[0],
                       adp[-1]-bdp[-1],k,aa[-1],min(positive),mean(positive),(t-q)/1000-60]
                x.extend(amarks[-2][k] for k in ("DW_2h","UPAS_2h","TS"))
                cases.append(dict(pair=pair,b=bt,a=at,brow=int(bmarks[-1]["row"]),arow=int(amarks[-2]["row"]),
                                  x=x,own=own,cue=adj,y=math.log1p(bmarks[-1]["fluken"])))
    return cases

def altfit(train,test,model):
    def features(e): return e["own"] if model=="own" else e["x"]+[e["cue"]] if model=="full" else e["x"]
    x=np.array([features(e) for e in train],float); z=np.array([features(e) for e in test],float)
    y=np.array([e["y"] for e in train],float); m=x.mean(axis=0); sd=x.std(axis=0); sd[sd==0]=1
    a=np.c_[np.ones(len(x)),(x-m)/sd]; b=np.c_[np.ones(len(z)),(z-m)/sd]
    pen=np.c_[np.zeros(x.shape[1]),np.sqrt(10)*np.eye(x.shape[1])]
    coef=np.linalg.lstsq(np.vstack([a,pen]),np.r_[y,np.zeros(x.shape[1])],rcond=None)[0]
    return b@coef,coef[-1]/sd[-1]

def main():
    data,ref,result=sys.argv[1:4]; out=json.load(open(result))["primary"]
    independent=recount(data,ref); raw=score.load(data,ref); primary,_=score.select(raw)
    assert len(independent)==len(primary)==out["n"]
    for a,b in zip(independent,primary):
        for field in ("pair","a","b","brow","arow","cue"): assert a[field]==b[field],field
        for field in ("x","own","y"): np.testing.assert_allclose(a[field],b[field],atol=1e-6,rtol=1e-9)
    for p in range(4):
        train=[e for e in independent if e["pair"]!=p]; test=[e for e in independent if e["pair"]==p]
        for model in ("own","base","full"):
            y,pcoef=altfit(train,test,model); exp=out["pairs"][str(p)]
            if model=="full": np.testing.assert_allclose(pcoef,exp["coef"],atol=5e-8)
            errs=(y-np.array([e["y"] for e in test]))**2
            for tag,v in exp["directions"].items():
                ix=np.array([e["b"]==tag for e in test]); assert ix.sum()==v["n"]
                np.testing.assert_allclose(errs[ix].mean(),v[model],atol=5e-8)
    # Mutate measurement fields at future times; at t itself retain B depth
    # (known boundary), mutate only target count. All selections must retain x.
    checks=0
    for b in sorted({e["b"] for e in primary}):
        case=next(e for e in primary if e["b"]==b); t=case["t"]
        changed={k:v.copy() for k,v in raw.items()}
        mask=np.isin(changed["tag"],[b,case["a"]]) & (changed["datetime"]>t)
        for k,v in [("fluken",123.),("depth_first",500.),("BUZZ_pres",1.)]: changed[k][mask]=v
        at=(changed["tag"]==b)&(changed["datetime"]==t)
        changed["fluken"][at]=123.
        c,_=score.select(changed)
        other=next(e for e in c if e["brow"]==case["brow"] and e["b"]==b)
        np.testing.assert_array_equal(other["x"],case["x"])
        assert other["arow"]==case["arow"] and other["cue"]==case["cue"]
        assert other["y"]==math.log1p(123.)
        checks+=1
    print(f"PASS: {len(independent)} independent keys and features, 24 held-direction model losses, 4 slopes, {checks} cutoff mutations")
if __name__=="__main__": main()
