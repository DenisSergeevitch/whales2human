"""Predeclared event extraction for an annotation-level conversation benchmark."""
import csv
import datetime as dt
import hashlib
import math
import re
from collections import Counter, defaultdict

SHA="17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
TYPES=("1+1+3","5R1","4R2","10i","5R2","6i","5R3","8R","3D","9i","7D2","7i","10R","2+3","6R","9R","4R1","7D1","8D","7C","1+31","3R","4D")
TASKS=("turn","timing","content","repair","initiation","ending","adaptation")
# sw106a attachment lost; sw133b lacks reliable focal marks.
EXCLUDE={"sw106a","sw133b"}
DAY=dt.timedelta

def parse_date(r):
    m=re.fullmatch(r"sw(\d{3})[a-z]",r["Tag"])
    assert m, r["Tag"]
    y=int(r["Date"][-4:])
    d=dt.date(y,1,1)+DAY(days=int(m.group(1))-1)
    if re.fullmatch(r"\d\d-\d\d-\d{4}",r["Date"]):
        assert d==dt.datetime.strptime(r["Date"],"%d-%m-%Y").date()
    return d.isoformat()

def logtime(x):return math.log1p(max(0,x))
def valid(a):
    try:
        n=int(a["nClicks"]); f=int(float(a["Focal"])); role=int(a["Whale"])
        if not 2<=n<=41 or f not in (0,1) or (role==1)!=(f==1):return None
        g=[float(a[f"ICI{i}"]) for i in range(1,n)]
        dur=sum(g)
        t=float(a["TsTo"]); stated=float(a["Duration"])
        if not all(math.isfinite(x) and x>0 for x in g) or not math.isfinite(t) or not math.isfinite(stated) or stated<=0 or abs(stated-dur)>.01:return None
        typ=a["guy_coda_type"]
        if typ not in TYPES:return None
        return dict(t=t,end=t+dur,n=n,dur=dur,first=g[0],spread=math.log(max(g)/min(g)),typ=typ,f=f,role=role,id=a["_id"])
    except (ValueError,KeyError,OverflowError):return None

def load(path,exclude_rec=False):
    assert hashlib.sha256(open(path,"rb").read()).hexdigest()==SHA
    with open(path,newline="") as f: allr=list(csv.DictReader(f))
    ct=Counter(raw_rows=len(allr))
    tags=defaultdict(Counter)
    for i,r in enumerate(allr):
        r["_id"]=i;r["_date"]=parse_date(r)
        if r["Tag"] in EXCLUDE:ct["excluded_tag_rows"]+=1;continue
        tags[r["_date"]][r["Tag"]]+=1
    chosen={d:min(c,key=lambda t:(-c[t],t)) for d,c in tags.items()}
    groups=defaultdict(list)
    for a in allr:
        if a["Tag"] in EXCLUDE:continue
        if a["Tag"]!=chosen[a["_date"]]:ct["alternate_view_rows"]+=1;continue
        if exclude_rec and a["REC"]=="sw061b00":ct["sensitivity_rec_rows"]+=1;continue
        ct["selected_rows"]+=1
        k=(a["_date"],a["Tag"],a["REC"],a["Bout"])
        if not all(k):ct["invalid_group_rows"]+=1;continue
        groups[k].append(a)
    ct["groups"]=len(groups)
    runs=[]
    for k,rs in sorted(groups.items()):
        try:
            ts=[float(r["TsTo"]) for r in rs]
            if not all(map(math.isfinite,ts)):raise ValueError
        except ValueError:ct["bad_clock_group_rows"]+=len(rs);continue
        rs=sorted(rs,key=lambda a:(float(a["TsTo"]),a["_id"]))
        v=[valid(a) for a in rs]
        bad=set()
        # All close/overlapping valid intervals in each group, not only adjacent rows.
        for i,a in enumerate(v):
            if a is None:continue
            for j in range(i+1,len(v)):
                if float(rs[j]["TsTo"])-a["end"]>=.05:break
                if v[j] is not None:bad.update((i,j))
        ct["invalid_rows"]+=sum(a is None for a in v)
        ct["overlap_or_close_rows"]+=len(bad)
        run=[]
        for i,a in enumerate(v):
            if a is None or i in bad:
                if run:runs.append((k,run));run=[]
                continue
            if run and a["t"]-run[-1]["end"]>60:
                runs.append((k,run));run=[];ct["long_gap_breaks"]+=1
            run.append(a);ct["clean_rows"]+=1
        if run:runs.append((k,run))
    ct["runs"]=len(runs);ct["runs_ge3"]=sum(len(r)>=3 for _,r in runs)
    return runs,dict(ct),chosen

def shape(r):
    # fixed 23-class source vocabulary. Missing flag and prehistory shape.
    if r is None:return [0.,0.,0.,0.,0.]+[0.]*len(TYPES)
    return [1.,float(r["n"]),math.log(r["dur"]),math.log(r["first"]),r["spread"]]+[float(r["typ"]==t) for t in TYPES]

def latest(p,pred):return next((r for r in reversed(p) if pred(r)),None)
def lag(t,r):return logtime(t-r["end"]) if r else logtime(60)
def context(a,p):
    focal=latest(p,lambda r:r["f"]==1)
    caller=latest(p,lambda r:r["f"]==a["f"] and (a["f"]==1 or r["role"]==a["role"]))
    other=latest(p,lambda r:r["f"]==0)
    prev=p[-1]
    past=p[-5:]
    switch=sum(x["f"]!=y["f"] for x,y in zip(past,past[1:]))/max(1,len(past)-1)
    cf=sum(r["f"]==1 and a["t"]-r["end"]<=10 for r in p)
    co=sum(r["f"]==0 and a["t"]-r["end"]<=10 for r in p)
    x=[float(a["f"]),logtime(len(p)),logtime(a["t"]-prev["end"]),lag(a["t"],focal),lag(a["t"],other),
       lag(a["t"],caller),logtime(cf),logtime(co),switch]
    return x+shape(focal)+shape(caller)+shape(other)
def cue(a,p):
    prior=latest(p,lambda r:r["f"]==a["f"] and (a["f"]==1 or r["role"]==a["role"]))
    changes=[float(prior is not None),float(prior is not None and prior["typ"]!=a["typ"]),
             (a["n"]-prior["n"]) if prior else 0.,math.log(a["dur"]/prior["dur"]) if prior else 0.]
    return shape(a)+changes

def build(runs):
    cases={t:[] for t in TASKS}; counts=Counter(); history=defaultdict(list); prior_returns=defaultdict(list)
    for k,run in runs:
        date,tag,rec,bout=k
        for i,a in enumerate(run[:-1]):
            p=[r for r in history[k] if r["end"]<=a["t"]-.05]+run[:i];n=run[i+1]
            if not p or not any(r["f"]==1 for r in p):
                counts["anchor_no_prior_focal"]+=1;continue
            gap=n["t"]-a["end"]
            assert gap>=.04999999
            x=context(a,p);z=cue(a,p)
            def add(task,target,base=x,extra=z,target_id=n["id"],contrast=None):
                cases[task].append(dict(date=date,group=k,anchor=a["id"],target_id=target_id,
                                        role=a["role"],anchor_f=a["f"],phase=int(a["t"]-p[-1]["end"]>=5),
                                        base=base,extra=extra,y=target,contrast=contrast))
            # All forecasts from marked nonfocal call ending, strictly next mark.
            if a["f"]==0 and gap<=10:
                add("turn",int(n["f"]==1))
                if n["f"]==1:
                    add("timing",int(gap<=2))
                    add("content",TYPES.index(n["typ"]))
                    # Prior adjacent returns within this clean run only.
                    returns=[(u,v) for u,v in prior_returns[k] if v["end"]<=a["t"]-.05]+[(u,v) for u,v in zip(run[:i],run[1:i]) if u["f"]==0 and v["f"]==1 and v["t"]-u["end"]<=10]
                    same=[v for u,v in returns if u["role"]==a["role"]]
                    other=[v for u,v in returns if u["role"]!=a["role"]]
                    if same and other and rec!="sw061b00":
                        add("adaptation",TYPES.index(n["typ"]),x+z+shape(returns[-1][1]),
                            shape(same[-1])+[logtime(len(same)),logtime(len(other))])
                    else:counts["adaptation_no_two_prior_partner_histories"]+=1
            if a["f"]==0 and i>0 and a["t"]-run[i-1]["end"]>=5:
                add("initiation",int(n["f"]==1 and gap<=5))
            if a["f"]==0:
                add("ending",int(gap>=5))
            if a["f"]==1:
                # Fixed issue 3 seconds after end. Retrospectively require a later focal mark.
                issue=a["end"]+3
                b=next((r for r in run[i+1:] if r["f"]==1),None)
                if b is None or not issue+.05<=b["t"]<=a["end"]+30:
                    counts["repair_no_eligible_later_focal"]+=1;continue
                # At issue, a mark may be in progress; exclude it rather than use its completed type.
                if any(r["t"]<issue+.05 and r["end"]>issue-.05 for r in run[i+1:]):
                    counts["repair_in_progress"]+=1;continue
                heard=[r for r in run[i+1:] if r["f"]==0 and r["end"]<=issue-.05]
                recent=heard[-1] if heard else None
                add("repair",int(a["typ"]==b["typ"]),x+z,
                    [float(bool(heard)),logtime(len(heard))]+shape(recent),b["id"],
                    contrast=int(bool(heard)))
        history[k].extend(run)
        prior_returns[k].extend((u,v) for u,v in zip(run,run[1:]) if u["f"]==0 and v["f"]==1 and v["t"]-u["end"]<=10)
    return cases,dict(counts)

if __name__=="__main__":
    import sys,json
    r,c,t=load(sys.argv[1]);q,n=build(r)
    print(json.dumps({"selection":c,"chosen":t,"counts":n,"coverage":{
        name:{"cases":len(a),"dates":len({r["date"] for r in a}),"groups":len({r["group"] for r in a})}
        for name,a in q.items()}},indent=2))
