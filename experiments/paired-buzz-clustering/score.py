"""T-3839 frozen pulse-clustering forecast; output aggregates only."""
import argparse, csv, hashlib, json
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from itertools import product
import numpy as np
import pandas as pd
import rdata

SHA="aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
REFSHA="e15928740edb2c4bf55448881eb01d27ce74e74dec62c82b9da954c380af6f61"
PAIRS=(("sw19_241a","sw19_241b"),("sw19_244a","sw19_245a"),
       ("sw19_255b","sw19_255c"),("sw19_259a","sw19_259b"))
FLAGS=("DW_2h","UPAS_2h","TS")
FIELDS=("datetime","depth_first","BUZZ_pres","fluken",*FLAGS)
def stamp(s): return datetime.fromisoformat(s).replace(tzinfo=timezone.utc).timestamp()
OMIT={"sw19_244a":(stamp("2019-09-02T15:51:00"),stamp("2019-09-02T20:14:00")),
      "sw19_255b":(stamp("2019-09-12T11:04:00"),stamp("2019-09-12T18:41:00"))}

def load(data,ref,original=False,omit=False,reader=None):
    assert hashlib.sha256(Path(data).read_bytes()).hexdigest()==SHA
    assert hashlib.sha256(Path(ref).read_bytes()).hexdigest()==REFSHA
    if reader is None:
        d=rdata.read_rda(data)
        f=d["mtab"]; raw={k:np.asarray(f[k],float) for k in FIELDS}
        raw.update(tag=np.asarray(f.ind,str),row=np.asarray(f.index,int),
                   baseline=np.asarray(d["fitBool_baseline"],float))
    else: raw=reader(Path(data))
    flags=raw["BUZZ_pres"].copy(); covered=np.zeros(len(flags),bool); repaired=Counter()
    for rec in csv.DictReader(open(ref,newline="")):
        i,j=int(rec["first_row"])-1,int(rec["last_row"])
        assert 0<=i<j<=len(flags)
        assert np.all(raw["tag"][i:j]==rec["deployment"])
        assert not covered[i:j].any()
        covered[i:j]=True
        if int(rec["add_starts_per_row"])>0:
            assert np.all(flags[i:j]==0)
            repaired[rec["deployment"]]+=j-i
            if not original: flags[i:j]=1
    assert repaired=={"sw19_244a":140,"sw19_255b":117}, repaired
    raw["BUZZ_pres"]=flags; raw["covered"]=covered
    raw["zeroed"]=np.zeros(len(flags),bool)
    if omit:
        for tag,(lo,hi) in OMIT.items():
            raw["zeroed"]|=(raw["tag"]==tag)&(raw["datetime"]>=lo)&(raw["datetime"]<=hi)
    return raw

def tag_rows(raw,tag):
    idx=np.flatnonzero(raw["tag"]==tag)
    idx=idx[np.argsort(raw["datetime"][idx],kind="stable")]
    d={k:v[idx] for k,v in raw.items()}
    dd=np.diff(d["datetime"])
    duplicate=np.r_[False,dd==0]|np.r_[dd==0,False]
    valid=(d["baseline"]==1)&~d["zeroed"]&~duplicate &np.isfinite(d["depth_first"]) &np.isfinite(d["fluken"]) &(d["fluken"]>=0)
    for k in FLAGS: valid&=np.isin(d[k],[0,1])
    d["valid"]=valid
    return d

def contiguous(d,l,r):
    return l>=0 and r<len(d["row"]) and np.all(abs(np.diff(d["datetime"][l:r+1])-60)<=.001)

def select(raw,shift=0,chart=False,nonoverlap=False):
    cases=[]; counts={}
    for pair,(a,b) in enumerate(PAIRS):
        for at,bt in ((a,b),(b,a)):
            A,B=tag_rows(raw,at),tag_rows(raw,bt); tA=A["datetime"]+shift
            c=Counter(); counts[bt]=c; prev=-np.inf
            for j,t in enumerate(B["datetime"]):
                c["opportunities"]+=1
                if not contiguous(B,j-6,j): c["B_gap"]+=1; continue
                if not B["valid"][j-6:j+1].all(): c["B_mask"]+=1; continue
                s=np.searchsorted(tA,t-120,side="right")-1
                if not (s>=5 and s+1<len(tA) and t-180<tA[s]<=t-120
                        and contiguous(A,s-5,s+1)):
                    c["A_gap"]+=1; continue
                if not A["valid"][s-5:s+2].all(): c["A_mask"]+=1; continue
                ba=B["BUZZ_pres"][j-6:j]; aa=A["BUZZ_pres"][s-5:s+1]
                if not np.isin(ba,[0,1]).all() or not np.isin(aa,[0,1]).all():
                    c["flag_missing"]+=1; continue
                if chart and not (A["covered"][s-5:s+1].all() and B["covered"][j-6:j].all()):
                    c["chart_missing"]+=1; continue
                if min(B["depth_first"][j],A["depth_first"][s+1])<100:
                    c["shallow"]+=1; continue
                k=int(aa.sum())
                if not 2<=k<=4: c["dose"]+=1; continue
                if nonoverlap and t-prev<360: c["overlap"]+=1; continue
                prev=t
                bdp=B["depth_first"]; adp=A["depth_first"]
                bf=np.log1p(B["fluken"][j-6:j]); af=np.log1p(A["fluken"][s-5:s+1])
                age=int(5-np.flatnonzero(aa)[-1]); lag=float(np.dot(aa,np.arange(5,-1,-1))/k)
                cue=int(np.dot(aa[:-1],aa[1:]))
                own=[bf[-1],bf.mean(),bf.std(),bdp[j]-bdp[j-3],bdp[j]-bdp[j-6],bdp[j],ba.sum(),ba[-1]]
                own += [B[k][j-1] for k in FLAGS]
                x=own+[af[-1],af.mean(),af.std(),adp[s+1],adp[s+1]-adp[s-2],adp[s+1]-adp[s-5],
                    adp[s+1]-bdp[j],k,aa[-1],age,lag,t-tA[s]-60]+[A[k][s] for k in FLAGS]
                y=np.log1p(B["fluken"][j])
                assert np.isfinite(x).all() and np.isfinite(y)
                cases.append(dict(pair=pair,a=at,b=bt,t=float(t),brow=int(B["row"][j]),
                    arow=int(A["row"][s]),k=k,age=age,cue=cue,x=np.asarray(x,float),
                    own=np.asarray(own,float),y=float(y),prior=float(bf[-1])))
                c["scored"]+=1
    return cases,counts

def fit(train,model):
    def feat(e): return e["own"] if model=="own" else np.r_[e["x"],e["cue"]] if model=="full" else e["x"]
    x=np.array([feat(e) for e in train]); y=np.array([e["y"] for e in train])
    mean=x.mean(0); sd=x.std(0); sd[sd==0]=1
    z=(x-mean)/sd; beta=np.linalg.solve(z.T@z+10*np.eye(z.shape[1]),z.T@(y-y.mean()))
    return (lambda e: float(y.mean()+((feat(e)-mean)/sd)@beta)),float(beta[-1]/sd[-1])

def aggregate(d,model):
    return float(np.mean([np.mean([q[model] for q in v["directions"].values()]) for v in d.values()]))

def predict(cases,rotations=False):
    pairs=sorted({e["pair"] for e in cases})
    if len(pairs)<2: return {"unscored":True,"pairs":pairs,"n":len(cases)}
    out={}; groups=[]; stats=[]
    for p in pairs:
        train=[e for e in cases if e["pair"]!=p]; test=[e for e in cases if e["pair"]==p]
        own,_=fit(train,"own"); base,_=fit(train,"base"); full,coef=fit(train,"full")
        ds={}
        for tag in sorted({e["b"] for e in test}):
            seq=[e for e in test if e["b"]==tag]; n=len(seq)
            y=np.array([e["y"] for e in seq]); c=np.array([e["cue"] for e in seq])
            po=np.array([own(e) for e in seq]); pb=np.array([base(e) for e in seq]); pf=np.array([full(e) for e in seq])
            l0=(pb-y)**2; l1=(pf-y)**2; gain=l0-l1
            by=defaultdict(list)
            for i,e in enumerate(seq): by[e["k"],e["age"]].append(i)
            movable=sum(len(idx) for idx in by.values() if len(set(c[idx]))>1)
            groups.append((p,tag,y,c,pf,coef,by))
            ds[tag]=dict(n=n,zero=int((c==0).sum()),nonzero=int((c>0).sum()),own=float(np.mean((po-y)**2)),
                         prior=float(np.mean([(e["prior"]-e["y"])**2 for e in seq])),
                         base=float(l0.mean()),full=float(l1.mean()),better=int((gain>1e-12).sum()),
                         worse=int((gain< -1e-12).sum()),worst_excess=float((-gain).max()),
                         movable=movable,mean_y=float(y.mean()),cue_counts=dict(Counter(map(int,c))))
        out[p]={"directions":ds,"coef":coef,"n":len(test),
            "zero":sum(v["zero"] for v in ds.values()),"nonzero":sum(v["nonzero"] for v in ds.values()),
            "movable":sum(v["movable"] for v in ds.values())}
        stats.append(float(np.mean([v["base"]-v["full"] for v in ds.values()])))
    avg={k:aggregate(out,k) for k in ("own","prior","base","full")}
    saving=avg["base"]-avg["full"]
    d=dict(n=len(cases),pairs=out,mean=avg,gain_pct=100*saving/avg["base"],
           sign_tail=sum(np.mean(np.array(stats)*sign)>=np.mean(stats)-1e-12 for sign in product([-1,1],repeat=len(stats)))/2**len(stats),
           omit_one_gain={p:float(np.mean([s for i,s in zip(pairs,stats) if i!=p])) for p in pairs},
           positive_pairs=sum(s>0 for s in stats),negative_coeff=sum(out[p]["coef"]<0 for p in pairs))
    if rotations:
        rng=np.random.default_rng(20261227); ge=0; losses=[]
        for _ in range(499):
            m=defaultdict(list)
            for p,tag,y,c,pf,coef,by in groups:
                q=c.copy()
                for idx in by.values():
                    n=len(idx); offset=int(rng.integers(1,n)) if n>1 else 0
                    q[idx]=np.roll(c[idx],offset)
                m[p].append(float(np.mean((pf+coef*(q-c)-y)**2)))
            loss=float(np.mean([np.mean(v) for v in m.values()])); losses.append(loss)
            ge+=loss<=avg["full"]+1e-12
        d["shift"]={"fraction":(ge+1)/500,"mean_loss":float(np.mean(losses)),
                    "better_or_equal":ge,"movable":sum(v["movable"] for v in out.values())}
    return d

def main():
    p=argparse.ArgumentParser(); p.add_argument("data"); p.add_argument("ref"); args=p.parse_args()
    raw=load(args.data,args.ref); c,g=select(raw)
    result={"primary":predict(c,True),"counts":g}
    for name,r,opt in (("original",load(args.data,args.ref,original=True),{}),
       ("omit_fault_windows",load(args.data,args.ref,omit=True),{}),
       ("chart_only",raw,{"chart":True}),("disjoint",raw,{"nonoverlap":True}),
       ("minus30",raw,{"shift":-30}),("plus30",raw,{"shift":30})):
        cc,gg=select(r,**opt); result[name]=predict(cc); result[name]["counts"]=gg
    print(json.dumps(result,indent=2,allow_nan=False))
if __name__=="__main__": main()
