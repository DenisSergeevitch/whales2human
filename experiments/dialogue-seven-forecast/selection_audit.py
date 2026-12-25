"""T-2937 post-score audit: selection using only rows started by anchor end."""
import csv, json, math, hashlib, runpy, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
M=runpy.run_path(str(Path(__file__).with_name("cases.py")))
def source(path,sensitivity):
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==M["SHA"]
    tags=defaultdict(Counter);src=[]
    with open(path,newline="") as f:
        for i,r in enumerate(csv.DictReader(f)):
            r["_id"]=i;r["_date"]=M["parse_date"](r)
            if r["Tag"] in M["EXCLUDE"]:continue
            tags[r["_date"]][r["Tag"]]+=1;src.append(r)
    chosen={d:min(c,key=lambda t:(-c[t],t)) for d,c in tags.items()};g=defaultdict(list)
    for r in src:
        k=(r["_date"],r["Tag"],r["REC"],r["Bout"])
        if r["Tag"]==chosen[k[0]] and all(k) and not(sensitivity and k[2]=="sw061b00"):
            g[k].append(r)
    return g

def screen(v,t):
    bad=set()
    for i,x in enumerate(v):
        if x is None:continue
        for j in range(i+1,len(v)):
            if t[j]-x["end"]>=.05:break
            if v[j] is not None:bad.update((i,j))
    runs=[];run=[]
    for i,x in enumerate(v):
        if x is None or i in bad:
            if run:runs.append(run);run=[]
        else:
            if run and x["t"]-run[-1]["end"]>60:runs.append(run);run=[]
            run.append(x)
    if run:runs.append(run)
    return runs,bad

def prefix(v,t,i):
    a=v[i];issue=a["end"]
    j=i+1
    while j<len(t) and t[j]<=issue:j+=1
    if j!=i+1:return False,False,"newer_onset_by_issue"
    runs,bad=screen(v[:j],t[:j])
    if i in bad:return False,False,"anchor_overlap_prefix"
    if not runs or runs[-1][-1]["id"]!=a["id"]:return False,False,"anchor_not_clean_prefix"
    p=[r for run in runs[:-1] for r in run if r["end"]<=a["t"]-.05]+runs[-1][:-1]
    if not any(r["f"]==1 for r in p):return False,False,"no_prior_focal"
    op=bool(len(runs[-1])>=2 and a["t"]-runs[-1][-2]["end"]>=5)
    return True,op,"eligible"

def digest(rows):
    z=sorted((r["anchor"],r["target"],r["h"],int(r["open"]),int(r["keep_all"]),int(r["keep_open"])) for r in rows)
    return hashlib.sha256(json.dumps(z,separators=(",",":")).encode()).hexdigest()

def collect(path,sensitivity=False):
    groups=source(path,sensitivity);r,_,_=M["load"](path,sensitivity);cases,_=M["build"](r)
    full={k:{(r["anchor"],r["target_id"]) for r in cases[k]} for k in ("ending","initiation")}
    audit=[];abst=Counter();excluded=Counter();uncertain=Counter()
    for k,src in sorted(groups.items()):
        try:
            t=[float(x["TsTo"]) for x in src]
            if not all(map(math.isfinite,t)):raise ValueError
        except ValueError:
            abst["bad_clock_group_rows"]+=len(src);continue
        src.sort(key=lambda r:(float(r["TsTo"]),r["_id"]))
        t=[float(x["TsTo"]) for x in src];v=[M["valid"](r) for r in src]
        _,bad=screen(v,t)
        for i,a in enumerate(v):
            if a is None or a["f"]!=0:continue
            abst["valid_nonfocal_anchors"]+=1
            eligible,op,why=prefix(v,t,i)
            if not eligible:abst[why]+=1;continue
            abst["prefix_eligible"]+=1
            if op:abst["prefix_openers"]+=1
            why=None
            if i+1==len(v):why="no_future_row"
            elif t[i+1]<=a["end"]:why="in_progress"
            elif t[i+1]-a["end"]>60:why="late_future_row"
            elif v[i+1] is None:why="invalid_future_row"
            if why:
                uncertain[why]+=1
                if op:uncertain["opener_"+why]+=1
                continue
            target=v[i+1];gap=target["t"]-a["end"];h=int(target["f"]==1 and gap<=5)
            pair=(a["id"],target["id"])
            ka=pair in full["ending"];ko=pair in full["initiation"]
            assert not ko or (ka and op)
            why=None if ka else ("anchor_future_collision" if i in bad else ("target_collision" if i+1 in bad else "other_full_file_rule"))
            if why:excluded[why]+=1
            if op and not ko:excluded["opener_"+(why or "other_full_file_rule")]+=1
            audit.append(dict(date=k[0],anchor=a["id"],target=target["id"],h=h,open=op,keep_all=ka,keep_open=ko,
                              reason=why,click5=a["n"]==5,gap=gap))
    assert full["ending"]=={(r["anchor"],r["target"]) for r in audit if r["keep_all"]}
    assert full["initiation"]=={(r["anchor"],r["target"]) for r in audit if r["keep_open"]}
    return audit,dict(abst),dict(uncertain),dict(excluded)

def counts(rows,key):
    return [sum(r["h"]==y for r in rows) for y in (0,1)]+[sum(r["h"]==y and r[key] for r in rows) for y in (0,1)]

def summary(rows,key):
    by=defaultdict(list)
    for r in rows:by[r["date"]].append(r)
    date={d:counts(rr,key) for d,rr in sorted(by.items())}
    both={d:k for d,k in date.items() if k[0] and k[1]}
    diff={d:k[3]/k[1]-k[2]/k[0] for d,k in both.items()}
    largest=min(date,key=lambda d:(-sum(date[d][:2]),d)) if date else None
    vv=np.array(list(diff.values()))
    choose=[v for d,v in diff.items() if d!=largest]
    mean=float(vv.mean()) if len(vv) else None
    ci=None
    if len(vv):
        ix=np.random.default_rng(29370).integers(0,len(vv),(1999,len(vv)))
        ci=np.quantile(vv[ix].mean(1),[.025,.975]).tolist()
    without=float(np.mean(choose)) if choose else None
    support=[sum(k[i] for k in both.values()) for i in (0,1)]
    gate=bool(len(both)>=6 and min(support)>=20 and mean<=-.10 and ci[1]<0 and without is not None and without<0)
    pool=counts(rows,key)
    return dict(pooled=pool,date_counts=date,paired_dates=len(both),paired_support=support,mean_retention_gap=mean,
                ci=ci,largest_date=largest,omit_largest=without,gate=gate,
                by_5_clicks={str(k):counts([r for r in rows if r["click5"]==k],key) for k in (False,True)},
                rapid_share_before=pool[1]/sum(pool[:2]) if sum(pool[:2]) else None,
                rapid_share_retained=pool[3]/sum(pool[2:]) if sum(pool[2:]) else None)

def synthetic_guard():
    # Known overlap created only by a future onset, after anchor issue.
    def event(i,t,d,f):return {"id":i,"t":t,"end":t+d,"f":f}
    v=[event(0,0,.5,1),event(1,6,.8,0),event(2,7,.4,1)]
    t=[x["t"] for x in v]
    eligible=prefix(v,t,1)
    # Future-onset row 20ms after issue causes full-file screen loss, not prefix.
    w=[v[0],v[1],event(3,6.82,.1,0),v[2]]
    tt=[x["t"] for x in w]
    assert prefix(w,tt,1)==eligible==(True,True,"eligible")
    assert 1 not in screen(v,t)[1] and 1 in screen(w,tt)[1]
    return "future-only injection leaves prefix decision unchanged but rejects full-file anchor"

def run(path):
    z={"source_sha256":M["SHA"],"synthetic_guard":synthetic_guard(),"count_order":["H0","H1","retained_H0","retained_H1"]}
    for s in (False,True):
        rr,ab,un,ex=collect(path,s)
        op=[r for r in rr if r["open"]]
        z["without_sw061b00" if s else "primary"]={
            "case_sha256":digest(rr),"counts":ab,"unscored":un,"exclusion_reasons":ex,
            "all":summary(rr,"keep_all"),"opening":summary(op,"keep_open"),
            "counterexamples":[{k:r[k] for k in ("date","anchor","target","h","open","reason")} for r in rr if r["h"] and not r["keep_all"]][:5]}
    print(json.dumps(z,indent=2,sort_keys=True,allow_nan=False))
if __name__=="__main__":run(sys.argv[1])
