"""Exploratory triadic local-role choice; ordered forms vs history and unordered forms."""
import sys,json,math,runpy
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
P=runpy.run_path(str(Path(__file__).with_name("transition_crosswalk.py")));Q=P["Q"];M=P["M"];T=P["T"]
def sim(a,b):
    return np.array([a["typ"]==b["typ"],a["n"]==b["n"],-abs(math.log(a["dur"]/b["dur"])),-abs(math.log(a["first"]/b["first"]))],float)
def feature(a,p,q,b,c,bt,ct,prior):
    d=lambda z:math.log1p(a["end"]-z["end"])
    freq=Counter(z["role"] for z in prior)
    adj=Counter(v["role"] for u,v in zip(prior,prior[1:]) if u["role"]==a["role"] and .05<=v["t"]-u["end"]<=10)
    dc=lambda z:math.log1p(z.get(c["role"],0))-math.log1p(z.get(b["role"],0))
    x=[d(c)-d(b),dc(freq),dc(adj),c["f"]-b["f"],a["f"],math.log1p(a["t"]-q["end"]),math.log1p(len(prior))]
    x+=list(sim(ct,a)-sim(bt,a))
    sx=sim(ct,p)-sim(bt,p);sy=sim(ct,q)-sim(bt,q)
    x+=list(sx+sy)
    x += [int(z["role"]==c["role"])-int(z["role"]==b["role"]) for z in (p,q)]
    return [float(v) for v in x],list(sy-sx)
def build(s19,res):
    for f,h in P["SRC"].items():P["verify"](Path(__file__).with_name(f),h)
    P["verify"](res,P["RESULT_SHA"]);runs,_,_=M["load"](s19);cases,_=M["build"](runs)
    old=json.load(open(res))["endpoints"]
    assert T["digest"](cases["content"])==old["content"]["case_sha256"]
    rows=[];skips=Counter()
    for (date,tag,rec,bout),run in runs:
        for i,a in enumerate(run):
            skips["clean_anchors"]+=1
            prev=[z for z in run[:i] if a["end"]-z["end"]<=60]
            roles={}
            for z in reversed(prev):
                if z["role"]!=a["role"]:roles.setdefault(z["role"],z)
            if len(roles)<2:skips["fewer_than_two_recent_other_roles"]+=1;continue
            b,c=list(roles.values())[:2]
            r=dict(anchor=a["id"],date=date,rec=rec,focal=a["f"],b=b["id"],c=c["id"],role_count=1+len(roles))
            if i+1==len(run):r["outcome"]="no_later_row"
            else:
                y=run[i+1];gap=y["t"]-a["end"]
                if not .05<=gap<=10:r["outcome"]="outside_gap"
                else:
                    value=y["role"];r.update(target=y["id"],outcome="A" if value==a["role"] else "B" if value==b["role"] else "C" if value==c["role"] else "other",third=value!=a["role"] and value!=run[i-1]["role"])
            p,q=run[i-2:i];r.update(p=p["id"],q=q["id"])
            if a["end"]-p["end"]>60 or a["end"]-q["end"]>60:r["grammar"]="older_slot_outside_window"
            else:
                older=[z for z in run[:i-2] if a["end"]-z["end"]<=60]
                bt=next((z for z in reversed(older) if z["role"]==b["role"]),None);ct=next((z for z in reversed(older) if z["role"]==c["role"]),None)
                if bt is None or ct is None:r["grammar"]="missing_older_template"
                else:
                    x,z=feature(a,p,q,b,c,bt,ct,prev);xx,zz=feature(a,q,p,b,c,bt,ct,prev)
                    # only acoustic forms swap; identity/time features belong to original slots
                    pp=dict(p,**{k:q[k] for k in ("typ","n","dur","first")});qq=dict(q,**{k:p[k] for k in ("typ","n","dur","first")})
                    xx,zz=feature(a,pp,qq,b,c,bt,ct,prev)
                    assert np.max(np.abs(np.array(x)-xx))<1e-12 and np.max(np.abs(np.array(z)+zz))<1e-12
                    r.update(grammar="eligible",bt=bt["id"],ct=ct["id"],base=x,order=z)
            rows.append(r)
    return sorted(rows,key=lambda r:r["anchor"]),dict(skips)
def summarize(rr):
    dates=defaultdict(Counter)
    for r in rr:
        d=dates[r["date"]];d["anchors"]+=1;d[r["outcome"]]+=1
        d["grammar_"+r["grammar"]]+=1
        if r.get("third"):d["third_mark"]+=1
        if r["grammar"]=="eligible":d["grammar_"+r["outcome"]]+=1
    total=Counter()
    for d in dates.values():total.update(d)
    return dict(n=len(rr),dates=len(dates),count=dict(total),by_date={k:dict(v) for k,v in sorted(dates.items())})
def fit_swap(X,Z,di,Y):
    V=np.column_stack((X,Z));W=np.column_stack((X,-Z));p=np.empty_like(Y)
    for d in sorted(set(di)):
        tr=di!=d;te=~tr;n=np.bincount(di[tr]);w=1/n[di[tr]];w/=w.sum()
        mu=w@V[tr];sd=np.sqrt(w@((V[tr]-mu)**2));sd[sd<1e-12]=1
        C=(V[tr]-mu)/sd;D=(W[te]-mu)/sd
        beta=np.linalg.solve(C.T@(w[:,None]*C)+.1*np.eye(V.shape[1]),C.T@(w[:,None]*Y[tr]))
        p[te]=np.clip(D@beta+w@Y[tr],0,1)
    tot=p.sum(1,keepdims=True)
    return np.divide(p,tot,out=np.full_like(p,.5),where=tot>0)
def score(rr):
    rr=[r for r in rr if r["grammar"]=="eligible" and r["outcome"] in ("B","C")]
    n=Counter(r["date"] for r in rr);lab=Counter(r["outcome"] for r in rr);largest=min(n,key=lambda d:(-n[d],d)) if n else None
    r=dict(n=len(rr),dates=len(n),labels=dict(lab),largest=largest,outside_largest=len(rr)-n.get(largest,0),coverage=bool(len(rr)>=50 and len(n)>=8 and min(lab.get("B",0),lab.get("C",0))>=10 and len(rr)-n.get(largest,0)>=20))
    if len(rr)<20 or len(n)<6:return dict(r,verdict="insufficient score-entry support")
    if len(rr)-max(n.values())<20:return dict(r,verdict="unsupported training fold (parent operator)")
    X=np.asarray([u["base"] for u in rr]);Z=np.asarray([u["order"] for u in rr]);day=np.asarray([u["date"] for u in rr]);days,di=np.unique(day,return_inverse=True)
    Y=np.eye(2)[[int(u["outcome"]=="C") for u in rr]];D=np.array([(di==j)/sum(di==j) for j in range(len(days))])
    p0=T["probabilities"](T["operator"](X,di),Y);p1=T["probabilities"](T["operator"](np.column_stack((X,Z)),di),Y);ps=fit_swap(X,Z,di,Y)
    loss=lambda p:D@np.sum((p-Y)**2,axis=1)
    a,b,c=map(loss,(p0,p1,ps));v=a-b;base=float(a.mean());gain=float(v.mean());rel=gain/base if base>0 else None
    boot=np.random.default_rng(301708).integers(0,len(days),(1999,len(days)));ci=np.quantile(v[boot].mean(1),[.025,.975]).tolist()
    rng=np.random.default_rng(301707);null=[]
    for k in range(199):
        perm=np.arange(len(rr))
        for d in range(len(days)):
            ix=np.flatnonzero(di==d);perm[ix]=rng.permutation(ix)
        p=T["probabilities"](T["operator"](np.column_stack((X,Z[perm])),di),Y)
        null.append(float(base-loss(p).mean()))
    tail=(1+sum(g>=gain for g in null))/200
    drop=float(v[days!=largest].mean());candidate=bool(r["coverage"] and rel is not None and rel>=.02 and ci[0]>0 and drop>0 and tail<=.05 and b.mean()<c.mean())
    return dict(r,base=base,added=float(b.mean()),swap=float(c.mean()),recency=float((D@(2*Y[:,1])).mean()),gain=gain,relative_gain=rel,ci=ci,omit_largest=drop,tail=tail,shuffle_quantiles=np.quantile(null,[.025,.5,.95,.975]).tolist(),predictions=[[u["anchor"],float(p0[i,1]),float(p1[i,1]),float(ps[i,1])] for i,u in enumerate(rr)],date_scores=[[str(d),float(x),float(y),float(z)] for d,x,y,z in zip(days,a,b,c)],verdict="candidate annotation signal" if candidate else "not a candidate")
def crosswalk(rr,a,b,dates,ms):
    mp,fw,_=Q["link"](a,b,dates,ms/1000);pos,bad=P["groups"](b,True);out=[]
    for r in rr:
        if r["outcome"] not in ("B","C"):continue
        i=r["anchor"];ids=[i,r["b"],r["c"]];m=[mp.get(k) for k in ids];z=dict(anchor=i,mapped=m,mapped_target=mp.get(r["target"]))
        if m[0] is None:why="no_anchor_link"
        else:
            bb=b[m[0]];cal=Q["calibration"](a,b,mp,a[i],bb,False);strict=Q["calibration"](a,b,mp,a[i],bb,True);z.update(prior_tag=cal,prior_rec=strict,strict_rec=bool(strict[0] and strict[1] and not strict[2] and bb["f"]==a[i]["f"]))
            if not(cal[0] and cal[1] and not cal[2] and bb["f"]==a[i]["f"]):why="prior_role_credit_failed"
            elif None in m:why="candidate_link_missing"
            elif any(b[k]["rec"]!=bb["rec"] for k in m):why="candidate_different_rec"
            elif any(a[k]["f"]!=b[l]["f"] for k,l in zip(ids,m)):why="candidate_focal_discordance"
            elif len({b[k]["role"] for k in m})!=3:why="role_partition_collapsed"
            else:
                z["candidate_roles_distinct"]=True
                target=z["mapped_target"]
                if target is None:why="target_link_missing"
                elif (bb["tag"],bb["rec"]) in bad:why="invalid_group_clock"
                else:
                    seq,idx=pos[bb["id"]]
                    if idx+1==len(seq) or seq[idx+1]["id"]!=target:why="not_immediate_target"
                    elif not .05<=b[target]["t"]-bb["end"]<=10:why="target_gap"
                    elif a[r["target"]]["f"]!=b[target]["f"] or b[target]["role"]!=b[m[1 if r["outcome"]=="B" else 2]]["role"]:why="target_role_disagreement"
                    else:why="scoreable"
        z["reason"]=why
        if r["grammar"]=="eligible":
            ids += [r[k] for k in ("p","q","bt","ct")];m=[mp.get(k) for k in ids];z["sequence_mapped"]=m
            if why!="scoreable":swhy=why
            elif None in m:swhy="sequence_link_missing"
            elif any(b[k]["rec"]!=bb["rec"] for k in m):swhy="sequence_different_rec"
            elif any(a[k]["f"]!=b[l]["f"] for k,l in zip(ids,m)):swhy="sequence_focal_discordance"
            elif any((a[u]["role"]==a[v]["role"])!=(b[x]["role"]==b[y]["role"]) for t,(u,x) in enumerate(zip(ids,m)) for v,y in zip(ids[t+1:],m[t+1:])):swhy="sequence_role_partition_disagreement"
            elif not (b[m[5]]["t"]<b[m[3]]["t"]<b[m[4]]["t"]<bb["t"] and b[m[6]]["t"]<b[m[3]]["t"]):swhy="sequence_order_disagreement"
            else:swhy="scoreable"
            z["sequence_reason"]=swhy
        out.append(z)
    return dict(links=len(mp),link_sha256=Q["hash_links"](mp),rows=out)

def main(s19,s01,res):
    rows,skips=build(s19,res);a,dates=Q["read"](s19,19);b,_=Q["read"](s01,1)
    cohorts={"primary":[r for r in rows if r["rec"]!="sw061b00"],"all":rows,"focal":[r for r in rows if r["rec"]!="sw061b00" and r["focal"]]}
    report=dict(sources=dict(S19A=M["SHA"],S01=Q["S01_SHA"],parent=P["RESULT_SHA"]),rows=rows,exclusions=skips,summary={k:summarize(v) for k,v in cohorts.items()},scores={k:score(v) for k,v in cohorts.items()},tolerances={})
    for ms in (.5,1.,2.):
        x=crosswalk(rows,a,b,dates,ms);by={z["anchor"]:z for z in x["rows"]}
        x["summary"]={}
        for k,rr in cohorts.items():
            zz=[by[r["anchor"]] for r in rr if r["anchor"] in by]
            x["summary"][k]=dict(n=len(zz),reasons=dict(Counter(z["reason"] for z in zz)),sequence_reasons=dict(Counter(z["sequence_reason"] for z in zz if "sequence_reason" in z)),strict_scoreable=sum(z.get("strict_rec",False) and z["reason"]=="scoreable" for z in zz),candidate_distinct=sum(z.get("candidate_roles_distinct",False) for z in zz))
        report["tolerances"][str(ms)]=x
    for ms in ("0.5","2.0"):
        if report["tolerances"][ms]["rows"]==report["tolerances"]["1.0"]["rows"]:
            del report["tolerances"][ms]["rows"];report["tolerances"][ms]["rows_identical_to_primary"]=True
    print(json.dumps(report,sort_keys=True,separators=(",",":"),allow_nan=False))
if __name__=="__main__":main(*sys.argv[1:])
