"""T-2937: label-free history support and local role partition crosswalk; no outcome scores."""
import json,sys,runpy
from pathlib import Path
from collections import Counter,defaultdict
P=runpy.run_path(str(Path(__file__).with_name("transition_crosswalk.py")));Q=P["Q"];M=P["M"];T=P["T"]
def parent(s19,res):
    for f,h in P["SRC"].items():P["verify"](Path(__file__).with_name(f),h)
    old=json.loads(P["verify"](res,P["RESULT_SHA"]))["endpoints"]
    runs,_,_=M["load"](s19);cases,_=M["build"](runs)
    for k,n in (("content",105),("adaptation",3)):
        assert len(cases[k])==n and T["digest"](cases[k])==old[k]["case_sha256"]
    content={r["anchor"]:r for r in cases["content"]};adapt={r["anchor"] for r in cases["adaptation"]}
    hist=defaultdict(list);ret=defaultdict(list);out=[]
    for group,run in runs:
        for i,z in enumerate(run):
            if z["f"] or not any(r["f"] for r in [u for u in hist[group] if u["end"]<=z["t"]-.05]+run[:i]):continue
            pp=[(u,v) for u,v in ret[group] if v["end"]<=z["t"]-.05]+[(u,v) for u,v in zip(run[:i],run[1:i]) if not u["f"] and v["f"] and v["t"]-u["end"]<=10]
            pairs=[dict(caller=u["id"],return_id=v["id"],same=u["role"]==z["role"]) for u,v in pp]
            both={p["same"] for p in pairs}=={True,False}
            r=dict(anchor=z["id"],date=group[0],rec=group[2],history=pairs,parent_content=z["id"] in content,parent_adaptation=z["id"] in adapt)
            if r["parent_content"]:r["target"]=content[z["id"]]["target_id"];assert r["parent_adaptation"]==(both and group[2]!="sw061b00")
            out.append(r)
        hist[group].extend(run);ret[group].extend((u,v) for u,v in zip(run,run[1:]) if not u["f"] and v["f"] and v["t"]-u["end"]<=10)
    assert sum(r["parent_content"] for r in out)==105 and sum(r["parent_adaptation"] for r in out)==3
    return sorted(out,key=lambda r:r["anchor"]),old["content"]["largest_date"]

def support(rows,largest):
    def one(rr):
        days=defaultdict(Counter)
        for r in rr:
            d=days[r["date"]];d["anchors"]+=1;n=len(r["history"]);d["h"+str(min(n,2))]+=1
            rel={p["same"] for p in r["history"]}
            d["both" if len(rel)==2 else "same_only" if rel=={True} else "different_only" if rel=={False} else "none"]+=1
        total=Counter()
        for d in days.values():total.update(d)
        return dict(total=dict(total),dates=len(days),ceiling_dates=sum(d["h2"]>0 for d in days.values()),both_dates=sum(d["both"]>0 for d in days.values()),by_date={k:dict(v) for k,v in sorted(days.items())})
    return {f"{kind}_{scope}{suffix}":one([r for r in rows if (kind=="prefix" or r["parent_content"]) and (scope=="all" or r["rec"]!="sw061b00") and (not suffix or r["date"]!=largest)]) for kind in ("prefix","content") for scope in ("all","exclude_sw061b00") for suffix in ("","_omit_largest")}

def cross(a,b,dates,rows,ms):
    mp,fw,_=Q["link"](a,b,dates,ms/1000);positions,bad=P["groups"](b,True)
    def successor(u,v):
        if (u["tag"],u["rec"]) in bad:return "invalid_group_clock"
        rr,i=positions[u["id"]]
        if i+1==len(rr) or rr[i+1]["id"]!=v["id"]:return "not_immediate"
        if not .05<=v["t"]-u["end"]<=10:return "gap"
        return "scoreable"
    out=[]
    for r in rows:
        i=r["anchor"];aa=a[i];j=mp.get(i);z=dict(anchor=i,s01_anchor=j)
        if j is None:why="ambiguous_anchor" if fw.get(i) else "no_anchor_link"
        else:
            bb=b[j];c=Q["calibration"](a,b,mp,aa,bb,False);d=Q["calibration"](a,b,mp,aa,bb,True)
            z.update(prior_tag=c,prior_rec=d,strict_rec=bool(d[0] and d[1] and not d[2] and bb["f"]==0))
            why=None if c[0] and c[1] and not c[2] and bb["f"]==0 else "prior_role_credit_failed"
        z["anchor_reason"]=why or "scoreable";pairs=[]
        for p in r["history"]:
            u=mp.get(p["caller"]);v=mp.get(p["return_id"]);o=dict(caller=p["caller"],return_id=p["return_id"],mapped_caller=u,mapped_return=v)
            if why:reason=why
            elif u is None or v is None:reason="pair_link_missing"
            elif b[u]["f"]!=0 or b[v]["f"]!=1:reason="pair_role_discordance"
            elif b[u]["rec"]!=bb["rec"] or b[v]["rec"]!=bb["rec"]:reason="different_rec"
            elif b[v]["end"]>bb["t"]-.05:reason="not_prior"
            else:reason=successor(b[u],b[v])
            o["reason"]=reason
            if reason=="scoreable":o["alt_same"]=b[u]["role"]==bb["role"]
            pairs.append(o)
        z["pairs"]=pairs
        if r["parent_content"]:
            k=mp.get(r["target"]);z["s01_target"]=k
            if why:reason=why
            elif k is None:reason="target_link_missing"
            elif b[k]["f"]!=1:reason="target_role_discordance"
            elif b[k]["rec"]!=bb["rec"]:reason="different_rec"
            else:reason=successor(bb,b[k])
            z["target_reason"]=reason
        out.append(z)
    return dict(links=len(mp),link_sha256=Q["hash_links"](mp),rows=out)

def summary(rows,zs):
    assert [r["anchor"] for r in rows]==[z["anchor"] for z in zs]
    def agg(scope):
        d=defaultdict(Counter);rel=Counter();reason=Counter();anc=Counter();target=Counter();flips=[];adapt=[]
        for r,z in zip(rows,zs):
            if scope=="content" and not r["parent_content"]:continue
            k=d[r["date"]];k["anchors"]+=1;anc[z["anchor_reason"]]+=1
            if z.get("target_reason"):target[z["target_reason"]]+=1
            orig=set();alt=set()
            for h,p in zip(r["history"],z["pairs"]):
                k["pairs"]+=1;reason[p["reason"]]+=1
                if p["reason"]!="scoreable":continue
                k["joint_pairs"]+=1;orig.add(h["same"]);alt.add(p["alt_same"]);rel[f"{int(h['same'])}->{int(p['alt_same'])}"]+=1
                if h["same"]!=p["alt_same"]:k["flips"]+=1;flips.append([r["anchor"],h["caller"],h["return_id"]])
            if orig=={True,False}:k["both_original_joint_pairs"]+=1
            if alt=={True,False}:k["both_alternate_joint_pairs"]+=1
            if z.get("strict_rec"):k["strict_anchor"]+=1
            if z.get("target_reason")=="scoreable" and r["rec"]!="sw061b00":
                k["joint_target"]+=1
                if len(orig)==2:k["both_original_joint_target"]+=1
                if len(alt)==2:k["both_alternate_joint_target"]+=1
                if len(orig)==len(alt)==2:k["both_joint_target_both_exports"]+=1
            if r["parent_adaptation"]:adapt.append(dict(anchor=r["anchor"],date=r["date"],target_reason=z["target_reason"],original_both=len(orig)==2,alt_both=len(alt)==2,strict=z.get("strict_rec",False)))
        total=Counter()
        for k in d.values():total.update(k)
        return dict(totals=dict(total),anchor_reasons=dict(anc),pair_reasons=dict(reason),target_reasons=dict(target),relations=dict(rel),flips=flips,adaptation=adapt,by_date={k:dict(v) for k,v in sorted(d.items())})
    return {k:agg(k) for k in ("prefix","content")}
def main(s19,s01,res):
    rows,largest=parent(s19,res);a,dates=Q["read"](s19,19);b,_=Q["read"](s01,1)
    out=dict(sources=dict(S19A=M["SHA"],S01=Q["S01_SHA"],parent=P["RESULT_SHA"]),largest=largest,rows=rows,support=support(rows,largest),tolerances={})
    for ms in (.5,1.,2.):
        result=cross(a,b,dates,rows,ms);result["summary"]=summary(rows,result["rows"]);out["tolerances"][str(ms)]=result
    for ms in ("0.5","2.0"):
        if out["tolerances"][ms]["rows"]==out["tolerances"]["1.0"]["rows"]:
            del out["tolerances"][ms]["rows"];out["tolerances"][ms]["rows_identical_to_primary"]=True
    print(json.dumps(out,sort_keys=True,separators=(",",":"),allow_nan=False))
if __name__=="__main__":main(*sys.argv[1:])
