"""Frozen repair issue-cue and retrospective return crosswalk, T-2937."""
import csv,math,json,runpy,sys
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
DIR=Path(__file__).parent
P=runpy.run_path(str(DIR/"transition_crosswalk.py"));Q=P["Q"];M=P["M"];T=P["T"];VIEWS=P["VIEWS"]

def parent(path,res):
    for f,h in P["SRC"].items():P["verify"](DIR/f,h)
    old=json.loads(P["verify"](res,P["RESULT_SHA"]))["endpoints"]["repair"]
    runs,_,_=M["load"](path);cs,_=M["build"](runs);rr=cs["repair"]
    assert len(rr)==171 and T["digest"](rr)==old["case_sha256"]
    X,Z,u,di,D,ct=T["arrays"](rr);Y=np.eye(2)[[r["y"] for r in rr]]
    ps=[T["probabilities"](T["operator"](x,di),Y) for x in (X,np.column_stack((X,Z)))]
    assert np.max(abs(np.array([D@np.sum((p-Y)**2,axis=1) for p in ps]).T-np.array([[v[2],v[3]] for v in old["date_scores"]])))<1e-9
    by={r["anchor"]:dict(anchor=r["anchor"],date=r["date"],target=r["target_id"],y=r["y"],p=[float(p[i,1]) for p in ps]) for i,r in enumerate(rr)}
    for _,run in runs:
        for i,z in enumerate(run):
            if z["id"] not in by:continue
            v=by[z["id"]];issue=z["end"]+3
            v["cue"]=[r["id"] for r in run[i+1:] if r["f"]==0 and r["end"]<=issue-.05]
    assert sum(bool(v["cue"]) for v in by.values())==20
    return by,old["largest_date"]

def inspect(anchor,old,grp,back,alt,a,types,same_rec):
    ix,bad=grp;key=(anchor["tag"],anchor["rec"] if same_rec else "")
    if key in bad:return dict(cue_reason="invalid_group_clock",target_reason="cue_unresolved")
    rows,i=ix[anchor["id"]];issue=anchor["end"]+3;limit=anchor["end"]+30
    q=dict(prior_close=sum(r["valid"] and r["end"]>anchor["t"]-.05 for r in rows[:i]))
    cue=[];last=anchor["end"];j=i+1
    def mapped(z):return back.get(z["id"]) if alt else z["id"]
    def error(z):
        if not z["valid"]:return "invalid_row"
        if z["t"]-last<.05:return "near_or_overlap"
        k=mapped(z)
        if k is not None and a[k]["f"]!=z["f"]:return "role_discordance"
        return None
    while j<len(rows) and rows[j]["t"]<issue+.05:
        z=rows[j];why=error(z)
        if not why and z["end"]>issue-.05:why="issue_guard"
        if not why and z["f"]==1:why="focal_return_before_issue"
        if why:return dict(q,cue_reason=why,cue_blocker=z["id"],target_reason="cue_unresolved")
        cue.append(z);last=z["end"];j+=1
    ids=[mapped(z) for z in cue]
    if None in ids:rel="unmatched"
    else:rel="same" if ids==old["cue"] else "different"
    q.update(cue_reason="scoreable",cue_ids=[z["id"] for z in cue],cue_mapped=ids,cue_relation=rel)
    while j<len(rows) and rows[j]["t"]<=limit:
        z=rows[j];why=error(z)
        if why:return dict(q,target_reason=why,target_blocker=z["id"])
        if z["f"]==1:
            k=mapped(z);relation="unmatched" if k is None else ("same" if k==old["target"] else "different")
            return dict(q,target_reason="scoreable",target=z["id"],target_mapped=k,target_relation=relation,
                        target_count=z["n"],target_gap=z["t"]-anchor["end"],linked_y=None if k is None else int(types[old["anchor"]]==types[k]))
        last=z["end"];j+=1
    return dict(q,target_reason="no_later_focal_in_window")

def summarize(rows,view):
    by=defaultdict(Counter);total=Counter();reasons=Counter();future=Counter();binary=Counter();relation=Counter();tr=Counter();strict=Counter();diff=[]
    for r in rows:
        q=r[view];d=by[r["date"]];d["parent"]+=1;reasons[q["cue_reason"]]+=1;future[q["target_reason"]]+=1
        if q["cue_reason"]!="scoreable":continue
        d["cue_scoreable"]+=1;total["cue_scoreable"]+=1
        if r.get("strict_rec"):strict["cue_scoreable"]+=1
        a,b=len(r["cue"]),len(q["cue_ids"]);binary[f"{int(a>0)}->{int(b>0)}"]+=1;relation[q["cue_relation"]]+=1
        if bool(a)!=bool(b):d["binary_flip"]+=1;total["binary_flip"]+=1
        if a!=b:d["count_change"]+=1;total["count_change"]+=1
        if r.get("strict_rec") and bool(a)!=bool(b):strict["binary_flip"]+=1
        if q["cue_relation"]!="same":diff.append(r["anchor"])
        if q["target_reason"]!="scoreable":continue
        d["target_scoreable"]+=1;total["target_scoreable"]+=1;tr[q["target_relation"]]+=1
        if q["linked_y"] is not None:
            d["linked_type"]+=1;total["linked_type"]+=1
            if q["linked_y"]!=r["y"]:d["type_flip"]+=1;total["type_flip"]+=1
            if q["cue_relation"]=="same":d["linked_type_same_cue"]+=1;total["linked_type_same_cue"]+=1
    return dict(totals=dict(total),cue_reasons=dict(reasons),target_reasons=dict(future),binary=dict(binary),cue_relation=dict(relation),target_relation=dict(tr),strict=dict(strict),different_or_unmatched_cue=diff,by_date={d:dict(v) for d,v in sorted(by.items())})

def score(rows,largest):
    def calc(rr):
        n=Counter(r["date"] for r in rr)
        if not n:return None
        b=[];c=[];lo=[];hi=[];alt=[]
        for r in rr:
            q=r["s01_rec"];h=q.get("linked_y");p0,p1=r["p"];y=r["y"];w=2/(len(n)*n[r["date"]])
            b.append(w*(p0-y)**2);c.append(w*(p1-y)**2)
            g=[w*((p0-u)**2-(p1-u)**2) for u in (0,1)]
            l=g if h is None else [g[h]];lo.append(min(l));hi.append(max(l))
            if h is not None:alt.append(g[h])
        return dict(n=len(rr),dates=len(n),base=math.fsum(b),added=math.fsum(c),gain=math.fsum(b)-math.fsum(c),flexible=len(rr)-len(alt),bounds=[math.fsum(lo),math.fsum(hi)],linked_gain=math.fsum(alt) if len(alt)==len(rr) else None)
    joint=[r for r in rows if r["s01_rec"].get("linked_y") is not None]
    same=[r for r in joint if r["s01_rec"]["cue_relation"]=="same"]
    return {k+suffix:calc([r for r in rr if r["date"]!=drop]) for k,rr in (("full",rows),("joint",joint),("same_cue",same)) for suffix,drop in (("",None),("_omit_largest",largest))}

def main(s19,s01,res):
    old,largest=parent(s19,res);a,dates=Q["read"](s19,19);b,_=Q["read"](s01,1)
    with open(s19,newline="") as f:types=[r["guy_coda_type"] for r in csv.DictReader(f)]
    groups={v:P["groups"](b if v.startswith("s01") else a,v.endswith("rec")) for v in VIEWS}
    out=dict(sources=dict(S19A=M["SHA"],S01=Q["S01_SHA"],parent=P["RESULT_SHA"]),counts=len(old),largest=largest,tolerances={})
    for ms in (.5,1.,2.):
        mp,fwd,_=Q["link"](a,b,dates,ms/1000);back={j:i for i,j in mp.items()};rows=[]
        for i,z in sorted(old.items()):
            r=dict(z);aa=a[i];j=mp.get(i);r["s01_anchor"]=j
            for v in VIEWS[:2]:r[v]=inspect(aa,z,groups[v],back,False,a,types,v.endswith("rec"))
            if j is None:why="ambiguous_anchor" if fwd.get(i) else "no_anchor_link"
            else:
                bb=b[j];c=Q["calibration"](a,b,mp,aa,bb,False);d=Q["calibration"](a,b,mp,aa,bb,True)
                r.update(prior_tag=c,prior_rec=d,strict_rec=bool(d[0] and d[1] and not d[2] and bb["f"]==1))
                why=None if c[0] and c[1] and not c[2] and bb["f"]==1 else "prior_role_credit_failed"
            for v in VIEWS[2:]:
                r[v]=dict(cue_reason=why,target_reason="cue_unresolved") if why else inspect(b[j],z,groups[v],back,True,a,types,v.endswith("rec"))
            rows.append(r)
        out["tolerances"][str(ms)]=dict(links=len(mp),link_sha256=Q["hash_links"](mp),rows=rows,summaries={v:summarize(rows,v) for v in VIEWS})
        if ms==1:out["scores"]=score(rows,largest)
    for ms in ("0.5","2.0"):
        if out["tolerances"][ms]["rows"]==out["tolerances"]["1.0"]["rows"]:
            del out["tolerances"][ms]["rows"];out["tolerances"][ms]["rows_identical_to_primary"]=True
    print(json.dumps(out,sort_keys=True,separators=(",",":"),allow_nan=False))
if __name__=="__main__":main(*sys.argv[1:])
