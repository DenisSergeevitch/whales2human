"""T-2937: audit identity, eligibility and labels of immediate marked transitions."""
import hashlib,json,math,runpy,sys
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np
DIR=Path(__file__).parent
Q=runpy.run_path(str(DIR/"opener_crosswalk.py"));M=Q["M"]
T=runpy.run_path(str(DIR/"test.py"))
SRC={"cases.py":"eb4b618021b403e8a1a5d58163c70c81f306e136a25e400d65d6f821216157d4","test.py":"b972c0666e0e19076a01855bd91a85018971f98c51324b689f73ef98c2dab412"}
RESULT_SHA="3c21ea32b2cbbfa18e2d94b969161f7f5daad52e3ba01b702b56e48a2fc14065"
TASKS=("ending","turn","timing","content")
VIEWS=("s19_rec","s19_tag","s01_rec","s01_tag")

def verify(path,sha):
    data=Path(path).read_bytes();assert hashlib.sha256(data).hexdigest()==sha,path
    return data

def parent(s19,res):
    for f,h in SRC.items():verify(DIR/f,h)
    result=json.loads(verify(res,RESULT_SHA))
    runs,_,_=M["load"](s19);cases,_=M["build"](runs)
    ret={};probs={}
    for task,n in zip(TASKS,(267,260,105,105)):
        rr=cases[task];orig=result["endpoints"][task]
        assert len(rr)==n and T["digest"](rr)==orig["case_sha256"]
        ret[task]={z["anchor"]:z for z in rr};assert len(ret[task])==n
        if task=="content":continue
        X,Z,u,di,D,ct=T["arrays"](rr);Y=np.eye(2)[np.array([r["y"] for r in rr])]
        ps=[T["probabilities"](T["operator"](x,di),Y) for x in (X,np.column_stack((X,Z)))]
        old=np.array([[v[2],v[3]] for v in orig["date_scores"]])
        ld=np.array([D@np.sum((p-Y)**2,axis=1) for p in ps]).T
        assert np.max(abs(ld-old))<1e-9
        probs[task]={str(z["anchor"]):[float(p[i,1]) for p in ps] for i,z in enumerate(rr)}
    assert all(set(ret[k])<=set(ret["ending"]) for k in TASKS)
    return ret,probs

def groups(rows,same_rec):
    g=defaultdict(list)
    for r in rows:g[(r["tag"],r["rec"] if same_rec else "")].append(r)
    pos={};bad=set()
    for k,rr in g.items():
        if any(r["t"] is None for r in rr):bad.add(k);continue
        rr.sort(key=lambda r:(r["t"],r["id"]))
        for i,r in enumerate(rr):pos[r["id"]]=(rr,i)
    return pos,bad

def next_mark(anchor,old,grp,rows,back,same_rec,alt,a):
    ix,bad=grp;key=(anchor["tag"],anchor["rec"] if same_rec else "")
    if key in bad:return {"reason":"invalid_group_clock"}
    rr,i=ix[anchor["id"]]
    out={"prior_close":sum(r["valid"] and r["end"]>anchor["t"]-.05 for r in rr[:i])}
    if i+1==len(rr):out["reason"]="no_next_row";return out
    z=rr[i+1];gap=z["t"]-anchor["end"];out.update(target=z["id"],gap=gap)
    if gap<.05:out["reason"]="near_or_overlap";return out
    if gap>60:out["reason"]="next_late";return out
    if not z["valid"]:out["reason"]="next_invalid";return out
    mapped=back.get(z["id"]) if alt else z["id"]
    rel="unmatched" if mapped is None else ("same" if mapped==old["target"] else "different")
    out.update(mapped=mapped,relation=rel,f=z["f"],count=z["n"])
    if mapped is not None:
        out["same_original_rec"]=a[mapped]["rec"]==a[old["anchor"]]["rec"]
        if a[mapped]["f"]!=z["f"]:out["reason"]="target_role_discordance";return out
    out["reason"]="scoreable";return out

def label(q,task):
    if q["reason"]!="scoreable":return None,q["reason"]
    if task=="ending":return int(q["gap"]>=5),"eligible"
    if q["gap"]>10:return None,"ineligible_gap_gt10"
    if task=="turn":return q["f"],"eligible"
    if q["f"]!=1:return None,"ineligible_nonfocal"
    if task=="timing":return int(q["gap"]<=2),"eligible"
    return q["count"],"eligible"

def summary(rows,ret,task,view,largest):
    old=ret[task];dates=defaultdict(Counter);rels=Counter();reason=Counter();binary=Counter();dis=[];strict=Counter();counts=Counter();membership=[]
    for r in rows:
        a=r["anchor"]
        if a not in old:continue
        q=r[view];d=dates[r["date"]];d["original"]+=1
        h,why=label(q,task);reason[why]+=1
        if h is None:
            d["unresolved"]+=1;membership.append(a);continue
        d["joint"]+=1;rels[q["relation"]]+=1
        n=r["original_count"];counts["agree" if n==q["count"] else "disagree"]+=1
        y=n if task=="content" else old[a]["y"]
        binary[f"{y}->{h}"]+=1
        if y!=h:dis.append(a);d["different_label"]+=1
        if view.startswith("s01") and r.get("strict_rec",False):strict["joint"]+=1;strict["different_label"]+=y!=h
        if q["relation"]=="different":d["different_target"]+=1
        if q["relation"]=="unmatched":d["unmatched_target"]+=1
    def date_rate(drop):
        v=[d["different_label"]/d["joint"] for k,d in dates.items() if d["joint"] and k!=drop]
        return None if not v else sum(v)/len(v)
    return dict(original=len(old),joint=sum(v["joint"] for v in dates.values()),reasons=dict(reason),relations=dict(rels),
                original_to_alt=dict(binary),click_count=dict(counts),differences=sorted(dis),unresolved=sorted(membership),strict_rec=dict(strict),
                date_rate=date_rate(None),date_rate_omit_largest=date_rate(largest),by_date={k:dict(v) for k,v in sorted(dates.items())})

def score(rows,ret,ps,task,largest):
    rs=[]
    for r in rows:
        a=r["anchor"]
        if a not in ret[task]:continue
        h,_=label(r["s01_rec"],task);p0,p1=ps[task][str(a)]
        rs.append((a,r["date"],ret[task][a]["y"],h,p0,p1))
    def eval_one(rr):
        n=Counter(r[1] for r in rr)
        if not n:return None
        gain=[];lo=[];hi=[];base=[];added=[];extra=[]
        for _,d,y,h,p0,p1 in rr:
            w=2/(len(n)*n[d]);g=[w*((p0-u)**2-(p1-u)**2) for u in (0,1)]
            gain.append(g[y]);base.append(w*(p0-y)**2);added.append(w*(p1-y)**2)
            vals=[0,1] if h is None else [h];lo.append(min(g[u] for u in vals));hi.append(max(g[u] for u in vals))
            if h is not None:extra.append(g[h])
        return dict(n=len(rr),dates=len(n),original_base=math.fsum(base),original_added=math.fsum(added),original_gain=math.fsum(gain),
                    flexible=sum(z[3] is None for z in rr),bounds=[math.fsum(lo),math.fsum(hi)],
                    alternate_gain=math.fsum(extra) if all(z[3] is not None for z in rr) else None)
    joint=[r for r in rs if r[3] is not None]
    return dict(full=eval_one(rs),omit_largest=eval_one([r for r in rs if r[1]!=largest]),joint=eval_one(joint),
                joint_omit_largest=eval_one([r for r in joint if r[1]!=largest]))

def main(s19,s01,res):
    ret,ps=parent(s19,res);a,dates=Q["read"](s19,19);b,_=Q["read"](s01,1)
    g={v:groups(b if v.startswith("s01") else a,v.endswith("rec")) for v in VIEWS}
    old={i:dict(anchor=i,target=z["target_id"],date=z["date"],original_count=a[z["target_id"]]["n"]) for i,z in ret["ending"].items()}
    largest={k:min(Counter(r["date"] for r in v.values()),key=lambda d:(-sum(r["date"]==d for r in v.values()),d)) for k,v in ret.items()}
    output={"sources":{"S19A":M["SHA"],"S01":Q["S01_SHA"],"parent":RESULT_SHA},"counts":{k:len(v) for k,v in ret.items()},
            "largest":largest,"predictions":ps,"tolerances":{}}
    for ms in (.5,1.,2.):
        links,fwd,_=Q["link"](a,b,dates,ms/1000);reverse={j:i for i,j in links.items()};rows=[]
        for i,z in sorted(old.items()):
            r=dict(z);aa=a[i]
            for v in VIEWS[:2]:r[v]=next_mark(aa,z,g[v],a,reverse,v.endswith("rec"),False,a)
            j=links.get(i);r["s01_anchor"]=j
            if j is None:
                for v in VIEWS[2:]:r[v]={"reason":"ambiguous_anchor" if fwd.get(i) else "no_anchor_link"}
            else:
                bb=b[j];c=Q["calibration"](a,b,links,aa,bb,False);d=Q["calibration"](a,b,links,aa,bb,True)
                r.update(prior_tag=c,prior_rec=d,strict_rec=bool(d[0] and d[1] and not d[2] and bb["f"]==0))
                for v in VIEWS[2:]:
                    if not(c[0] and c[1] and not c[2] and bb["f"]==0):r[v]={"reason":"prior_role_credit_failed"}
                    else:r[v]=next_mark(bb,z,g[v],b,reverse,v.endswith("rec"),True,a)
            rows.append(r)
        sums={k:{v:summary(rows,ret,k,v,largest[k]) for v in VIEWS} for k in TASKS}
        output["tolerances"][str(ms)]=dict(links=len(links),link_sha256=Q["hash_links"](links),rows=rows,summaries=sums)
        if ms==1:output["scores"]={k:score(rows,ret,ps,k,largest[k]) for k in TASKS if k!="content"}
    # Compact storage only: identical sensitivity rows reference the primary rows.
    for ms in ("0.5","2.0"):
        v=output["tolerances"][ms]
        if v["rows"]==output["tolerances"]["1.0"]["rows"]:
            del v["rows"];v["rows_identical_to_primary"]=True
    print(json.dumps(output,sort_keys=True,separators=(",",":"),allow_nan=False))
if __name__=="__main__":main(*sys.argv[1:])
