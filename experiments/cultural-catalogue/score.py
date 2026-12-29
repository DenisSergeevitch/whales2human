"""Single-question exploratory analysis; see plan.md."""
import csv, hashlib, json, math, sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
import numpy as np
EXPECTED = {
"DominicaCodas.csv":"53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
"hours-other.csv":"52b78ad12439eed24f2ebbf9ba031b0efbdd28fbda1dae4486d9520a225830ed",
"pace-other.csv":"96f19743a4a2a8e1de705f7653856e1b536b18f8f1cd438221d74d9f2427d06e",
"anchors.csv":"1d9de1fb05b025b2d9898b223c685cc99c72c6036ca84b7a4cb087457fdf737c"}
def read(root,name):
    p=root/name;assert hashlib.sha256(p.read_bytes()).hexdigest()==EXPECTED[name]
    return list(csv.DictReader(p.open(encoding="utf-8-sig",newline="")))
def f(x):
    try:return float(x)
    except (ValueError,TypeError):return float("nan")
def finite(xs):return all(map(math.isfinite,xs))
def boot(d,seed):
    a=np.array(d);rng=np.random.default_rng(seed)
    return np.quantile(a[rng.integers(0,len(a),(10000,len(a)))].mean(axis=1),[.025,.975]).tolist()


def culture(root):
    raw=read(root,"DominicaCodas.csv"); nums=Counter()
    for r in raw:
        try:nums[int(r["codaNUM2018"])]+=1
        except ValueError:pass
    by=defaultdict(list);flow=Counter(raw=len(raw))
    for r in raw:
        try:
            k=int(r["codaNUM2018"])
            if not 1<=k<=4930 or nums[k]!=1:continue
            day=datetime.strptime(r["Date"].replace("-","/"),"%d/%m/%Y").date()
            ident=r["IDN"].strip()
            if len(ident)!=4 or not ident.isdigit() or ident in ("0000","9999"):continue
            label=r["CodaType"].strip();unit=r["Unit"].strip();clan=r["Clan"].strip()
            if any(not x or x.lower() in ("unknown","na","nan","0") for x in (label,unit,clan)) or "NOISE" in label.upper():continue
            n=int(r["nClicks"]);g=[f(r["ICI"+str(j)]) for j in range(1,n)]
            if not 3<=n<=10 or not finite(g) or min(g)<.015:continue
            by[(ident,day)].append((clan,unit,label))
        except (ValueError,KeyError):continue
    flow["eligible_named_rows"]=sum(map(len,by.values()));flow["caller_days"]=len(by)
    by_ind=defaultdict(list)
    for (i,d),r in by.items():by_ind[i].append(d)
    case=[]
    units=set()
    for focal,dates in sorted(by_ind.items()):
        dates=sorted(dates)
        for year in sorted(set(d.year for d in dates)):
            trial=[d for d in dates if d.year==year and len(by[focal,d])>=5]
            if not trial:continue
            day=trial[0];prior=[d for d in dates if d<day]
            if len(prior)<3:continue
            labels={(c,u) for d in prior+[day] for c,u,t in by[focal,d]}
            if len(labels)!=1:continue
            clan,unit=next(iter(labels));seen={t for d in prior for c,u,t in by[focal,d]}
            global_ct=Counter();unit_ct=Counter();other_ct=Counter();sd=set();od=set()
            for (i,d),rr in by.items():
                if i==focal or d>=day:continue
                for c,u,t in set(rr):
                    if c!=clan:continue
                    global_ct[t]+=1
                    if u==unit:unit_ct[t]+=1;sd.add((i,d))
                    else:other_ct[t]+=1;od.add((i,d))
            if len(sd)<3 or len(od)<3:continue
            candidates=sorted(set(global_ct)-seen);targets=sorted({t for c,u,t in by[focal,day]}&set(candidates))
            if not targets:continue
            p0=np.array([1+global_ct[t] for t in candidates],float);p0/=p0.sum()
            pu=np.array([1+unit_ct[t] for t in candidates],float);pu/=pu.sum()
            po=np.array([1+other_ct[t] for t in candidates],float);po/=po.sum()
            ix=[candidates.index(t) for t in targets]
            losses=[float(-np.log(p[ix]).mean()) for p in (p0,.5*p0+.5*pu,.5*p0+.5*po)]
            case.append((year,unit,len(targets),losses));units.add(unit)
    byyear=defaultdict(list)
    for y,u,n,l in case:byyear[y].append(l)
    result={"flow":dict(flow),"focal_years":len(case),"novel_type_targets":sum(r[2] for r in case),"years":len(byyear),"units":len(units)}
    if not byyear:result["verdict"]="NO_ELIGIBLE_TARGETS";return result
    vals=np.array([np.mean(v,axis=0) for y,v in sorted(byyear.items())]);d=vals[:,0]-vals[:,1];means=vals.mean(axis=0)
    result.update(log_loss=means.tolist(),gain_pct=float(100*d.mean()/means[0]) if means[0] else None,
                  gain_ci=boot(d,20261230),decoy_gain=float((vals[:,2]-vals[:,1]).mean()),
                  breakdown={str(y):{"focal_years":len(v),"loss":np.mean(v,axis=0).tolist()} for y,v in sorted(byyear.items())})
    sup=len(case)>=20 and len(byyear)>=4 and len(units)>=4
    result["verdict"]="SUPPORTED_CATALOGUE_PREDICTION" if sup and means[0]>0 and result["gain_pct"]>=5 and result["gain_ci"][0]>0 and result["decoy_gain"]>0 else ("NOT_SUPPORTED" if sup else "UNDER_SUPPORTED")
    return result

if __name__=="__main__":
    root=Path(sys.argv[1])
    print(json.dumps(culture(root),indent=2,sort_keys=True))
