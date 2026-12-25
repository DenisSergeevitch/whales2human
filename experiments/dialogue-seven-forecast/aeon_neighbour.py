"""AEON nearer-bearing pace forecast, with a date-separated holdout."""
import csv, gzip, hashlib, json, math, re, sys, datetime as dt
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
PREFIXES=("", "sides-", "last-", "inner-", "again-", "course-", "third-")
EARLY=(30.,60.,90.,120.)
def read_inputs(root,require_all=True):
    root=Path(root); pins=json.loads(Path(__file__).with_name("aeon-neighbour-pins.json").read_text())
    for name,p in pins.items():
        raw=(root/name).read_bytes()
        assert len(raw)==p["bytes"] and hashlib.sha256(raw).hexdigest()==p["sha256"]
        assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==p["blob"]
    rows={};quarantine=set();ct=Counter()
    for prefix in PREFIXES:
        tracks=defaultdict(list)
        with gzip.open(root/(prefix+"tracks.csv.gz"),"rt",newline="") as f:
            for r in csv.DictReader(f):
                if r["tilt"]!="0":continue
                k=(r["recording"],r["station_day"],int(r["whale"]))
                tracks[k].append((float(r["second"]),float(r["bearing"])))
        with open(root/(prefix+"pace.csv"),newline="") as f:
            for r in csv.DictReader(f):
                ct["pace_rows"]+=1
                k=(r["recording"],r["station_day"],int(r["whale"]))
                w=tuple(sorted(tracks.get(k,[]))); item=(tuple(r.items()),w)
                if k in rows:
                    if rows[k]==item:ct["identical_repeat_keys"]+=1
                    else:quarantine.add(k[0]);ct["conflicting_repeat_keys"]+=1
                else:rows[k]=item
    ct["quarantined_recordings"]=len(quarantine)
    good={}
    for k,(items,w) in sorted(rows.items()):
        r=dict(items)
        if k[0] in quarantine:ct["quarantined_keys"]+=1;continue
        if not w or len({x[0] for x in w})!=len(w) or not all(math.isfinite(x) and math.isfinite(y) for x,y in w):
            ct["missing_or_invalid_track"]+=1;continue
        if w[0][0]!=float(r["start"]) or w[-1][0]!=float(r["end"]) or abs(sum(x[1] for x in w)/len(w)-float(r["bearing"]))>.06:
            ct["track_crosswalk_failed"]+=1;continue
        m=re.search(r"(?<!\d)(\d{8})(?:T|_)",k[0])
        if m is None:ct["unparsed_date"]+=1;continue
        date=dt.datetime.strptime(m.group(1),"%Y%m%d").date()
        if date<=dt.date(2023,12,17):split="train"
        elif date>=dt.date(2024,1,1):split="test"
        else:ct["gap_keys"]+=1;continue
        ct["crosswalked"]+=1
        e=dict(w)
        if require_all and any(t not in e for t in EARLY):ct["incomplete_early_track"]+=1;continue
        def log(v):
            try:a=float(v);return math.log(a) if .35<a<2 else None
            except ValueError:return None
        early,late=log(r["early"]),log(r["late"])
        if early is None:ct["missing_early_pace"]+=1;continue
        y,week,_=date.isocalendar()
        good[k]=dict(early=early,late=late,angles=tuple(e[t] for t in EARLY) if require_all else {int(t):e[t] for t in EARLY if t in e},date=date.isoformat(),
                     week=f"{y}-{week:02d}",split=split,deployment=k[0].split(".")[0])
    ct["early_support_keys"]=len(good)
    return good,dict(ct)
def angular(a,b):
    return [abs((x-y+180)%360-180) for x,y in zip(a,b)]
def make_cases(good):
    groups=defaultdict(list)
    for k,g in good.items():groups[k[:2]].append(k)
    cases=[]; ct=Counter()
    for group,keys in sorted(groups.items()):
        for k in sorted(keys):
            a=good[k]
            if a["late"] is None:ct["missing_focal_late"]+=1;continue
            opts=[]
            for j in keys:
                if k==j:continue
                gaps=angular(a["angles"],good[j]["angles"])
                if min(gaps)>=12:opts.append((float(np.median(gaps)),j))
            opts.sort()
            if len(opts)<2:ct["fewer_than_two_candidates"]+=1;continue
            if any(min(angular(good[x]["angles"],good[y]["angles"]))<12 for i,(_,x) in enumerate(opts) for _,y in opts[:i]):
                ct["ambiguous_candidate_pair"]+=1;continue
            diff=opts[1][0]-opts[0][0]
            if diff<10:ct["angular_margin_failed"]+=1;continue
            values=np.array([good[j]["early"] for _,j in opts])
            mu=float(values.mean()); x=[a["early"],mu,float(values.std()),math.log(len(opts)),(a["early"]-mu)**2,opts[0][0]/180,diff/180]
            cases.append(dict(key=k,week=a["week"],date=a["date"],split=a["split"],deployment=a["deployment"],
                              x=x,y=a["late"],opts=[j for _,j in opts],residuals=(values-mu).tolist()))
            ct["eligible"]+=1
    return cases,dict(ct)
def weights(rows):
    c=Counter(r["week"] for r in rows);return np.array([1/(len(c)*c[r["week"]]) for r in rows])
def fit(rows,kind):
    X=np.array([r["x"]+([] if kind=="base" else [r["residuals"][0 if kind=="near" else -1]]) for r in rows]);y=np.array([r["y"] for r in rows]);w=weights(rows)
    m=w@X;s=np.sqrt(w@((X-m)**2));s[s<1e-12]=1
    z=np.column_stack([np.ones(len(X)),(X-m)/s]);pen=np.diag([0]+[.01]*X.shape[1])
    c=np.linalg.solve(z.T@(w[:,None]*z)+pen,z.T@(w*y))
    if kind!="base" and c[-1]<0:
        q=fit(rows,"base");return (np.r_[q[0],m[-1]],np.r_[q[1],s[-1]],np.r_[q[2],0.])
    return (m,s,c)
def prediction(rows,model,kind,random=None):
    m,s,c=model
    X=np.array([r["x"]+([] if kind=="base" else [r["residuals"][int(random.integers(len(r["residuals"]))) if random is not None else (0 if kind=="near" else -1)]]) for r in rows])
    return c[0]+((X-m)/s)@c[1:]
def hash_cases(cases):
    # Stable keys and exact feature/label values, not public case-level source rows.
    return hashlib.sha256(json.dumps(cases,sort_keys=True,separators=(",",":")).encode()).hexdigest()
def summarize(rows):
    return dict(rows=len(rows),recordings=len({r["key"][0] for r in rows}),dates=len({r["date"] for r in rows}),
                weeks=len({r["week"] for r in rows}),deployments=sorted({r["deployment"] for r in rows}),
                candidates=dict(sorted(Counter(len(r["opts"]) for r in rows).items())))
def score(cases):
    train=[r for r in cases if r["split"]=="train"]; test=[r for r in cases if r["split"]=="test"]
    out=dict(train=summarize(train),test=summarize(test),case_sha256=hash_cases(cases),fits=0)
    if any(len(x)<50 or len({r["week"] for r in x})<10 for x in (train,test)) or len({r["deployment"] for r in test})<2:
        out["verdict"]="no-go: coverage";return out
    models={k:fit(train,k) for k in ("base","near","far")}
    y=np.array([r["y"] for r in test]); preds={k:prediction(test,v,k) for k,v in models.items()}
    preds["persistence"]=np.array([r["x"][0] for r in test])
    errors={k:(p-y)**2 for k,p in preds.items()};weeks=sorted({r["week"] for r in test})
    ids=np.array([weeks.index(r["week"]) for r in test]);n=np.bincount(ids);per={k:np.bincount(ids,e)/n for k,e in errors.items()}
    mse={k:float(v.mean()) for k,v in per.items()}
    gain=lambda a,b:float(1-np.mean(b)/np.mean(a))
    g=gain(per["base"],per["near"]);rg=np.random.default_rng(20261225);boot=rg.integers(len(weeks),size=(3999,len(weeks)))
    ci=np.percentile(1-per["near"][boot].mean(1)/per["base"][boot].mean(1),[2.5,97.5]).tolist()
    biggest=int(np.argmax(n));omit=np.arange(len(weeks))!=biggest;omitgain=gain(per["base"][omit],per["near"][omit])
    rng=np.random.default_rng(20261226);w=weights(test)
    null=np.array([w@((prediction(test,models["near"],"near",rng)-y)**2) for _ in range(199)])
    tail=(1+int(np.sum(null<=mse["near"])))/200
    site={}
    for dep in sorted({r["deployment"] for r in test}):
        rr=[i for i,r in enumerate(test) if r["deployment"]==dep];xx=[test[i] for i in rr];ww=weights(xx)
        v={k:float(ww@e[rr]) for k,e in errors.items()}
        site[dep]=dict(rows=len(rr),weeks=len({r["week"] for r in xx}),mse=v,gain=1-v["near"]/v["base"])
    held=bool(g>=.02 and ci[0]>0 and mse["near"]<mse["far"] and omitgain>0 and tail<.05)
    out.update(fits=3,models={k:[a.tolist() for a in v] for k,v in models.items()},mse=mse,gain=g,ci=ci,
               far_gain=gain(per["base"],per["far"]),largest_week=weeks[biggest],omit_largest_gain=omitgain,
               random_mse_quantiles=np.percentile(null,[2.5,50,97.5]).tolist(),random_tail=tail,
               by_deployment=site,week_scores=[dict(week=k,rows=int(n[i]),**{s:float(e[i]) for s,e in per.items()}) for i,k in enumerate(weeks)],
               verdict="exploratory hint" if held else "inconclusive: candidate gate failed")
    return out
def main(root):
    good,ct=read_inputs(root);cases,counts=make_cases(good)
    print(json.dumps(dict(validation=ct,screen=counts,**score(cases)),sort_keys=True,indent=2))
if __name__=="__main__":main(sys.argv[1])
