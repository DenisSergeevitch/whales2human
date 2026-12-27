"""T-2937: cross-export marked opener outcomes and documented audio-placement coverage."""
import bisect,csv,hashlib,json,math,re,runpy,sys
from pathlib import Path
from collections import Counter,defaultdict
M=runpy.run_path(str(Path(__file__).with_name("cases.py")))
S01_SHA="1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
B_SHA="13b06afac1325dea05606bed95e5e3f750571ffb19a2953aea31cbe7ecd96f4b"
def finite(x):
    try:
        x=float(x);return x if math.isfinite(x) else None
    except (ValueError,TypeError):return None
def read(path,which):
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==(M["SHA"] if which==19 else S01_SHA)
    out=[];dates=defaultdict(set)
    with open(path,newline="") as f:
        for i,r in enumerate(csv.DictReader(f)):
            if which==19:
                tag=r["Tag"];date=M["parse_date"](r);dates[tag].add(date)
                r["_id"]=i;v=M["valid"](r)
            else:
                z=re.match(r"^(sw\d{3}[a-z])",r["REC"]);tag=z.group(1) if z else "";v=None
            t=finite(r["TsTo"]);stated=finite(r["Duration"])
            a=dict(id=i,tag=tag,rec=r["REC"],t=t,stated=stated,valid=False)
            if which==19:
                if v is not None:
                    g=[float(r[f"ICI{j}"]) for j in range(1,v["n"])]
                    a.update(n=v["n"],g=g,end=v["end"],f=v["f"],role=v["role"],valid=True)
            else:
                try:
                    n=int(r["nClicks"]);role=float(r["Whale"])
                    if not (2<=n<=29 and role.is_integer() and role>0 and t is not None and stated is not None and stated>0):raise ValueError
                    g=[float(r[f"ICI{j}"]) for j in range(1,n)]
                    if not all(math.isfinite(x) and x>0 for x in g) or abs(sum(g)-stated)>.01:raise ValueError
                    a.update(n=n,g=g,end=t+sum(g),f=int(role==1),role=int(role),valid=True)
                except (ValueError,TypeError,KeyError,OverflowError):pass
            out.append(a)
    return out,dates

def hash_links(a):
    return hashlib.sha256(json.dumps(sorted(a.items()),separators=(",",":")).encode()).hexdigest()

def link(a,b,dates,tol):
    by=defaultdict(list)
    for r in b:
        if r["valid"] and len(dates[r["tag"]])==1:by[(r["tag"],r["n"])].append(r)
    for l in by.values():l.sort(key=lambda r:(r["t"],r["id"]))
    times={k:[r["t"] for r in v] for k,v in by.items()};forward=defaultdict(list);back=defaultdict(list)
    for r in a:
        k=(r["tag"],r.get("n"))
        if not r["valid"] or len(dates[r["tag"]])!=1 or k not in by:continue
        t=r["t"];tt=times[k]
        for q in by[k][bisect.bisect_left(tt,t-tol):bisect.bisect_right(tt,t+tol)]:
            if abs(q["t"]-t)<=tol and all(abs(x-y)<=tol for x,y in zip(r["g"],q["g"])):
                forward[r["id"]].append(q["id"]);back[q["id"]].append(r["id"])
    return {i:l[0] for i,l in forward.items() if len(l)==1 and len(back[l[0]])==1},forward,back

def calibration(a,b,links,x,y,same_rec):
    count=[0,0,0]
    for i,j in links.items():
        r=a[i];q=b[j]
        if r["tag"]!=x["tag"] or (same_rec and q["rec"]!=y["rec"]):continue
        if r["end"]<=x["t"]-.05 and q["end"]<=y["t"]-.05:
            count[r["f"]]+=1
            if r["f"]!=q["f"]:count[2]+=1
    return count

def evaluate(a,b,links,fwd,back,cases):
    groups=defaultdict(list)
    for r in b:groups[r["rec"]].append(r)
    for k,rr in groups.items():
        if all(r["t"] is not None for r in rr):rr.sort(key=lambda r:(r["t"],r["id"]))
    reverse={v:k for k,v in links.items()};out=[]
    for old in cases:
        i=old["anchor"];x=a[i];o=dict(anchor=i,date=old["date"],status=old["status"],old_h=old["y"],old_target=old["target"],s01_anchor=links.get(i),h=None)
        if i not in links:
            o["reason"]="ambiguous_anchor" if fwd.get(i) else "no_anchor_link";out.append(o);continue
        y=b[links[i]];c=calibration(a,b,links,x,y,False);d=calibration(a,b,links,x,y,True)
        o.update(prior_tag_credit=c,prior_rec_credit=d,rec_calibrated=bool(d[0] and d[1] and not d[2] and y["f"]==0))
        if not (c[0] and c[1] and not c[2] and y["f"]==0):o["reason"]="prior_role_credit_failed";out.append(o);continue
        rr=groups[y["rec"]]
        if any(r["t"] is None for r in rr):o["reason"]="invalid_rec_clock";out.append(o);continue
        j=next(k for k,r in enumerate(rr) if r["id"]==y["id"])
        if j+1==len(rr):o["reason"]="no_next_row";out.append(o);continue
        z=rr[j+1];o["s01_target"]=z["id"];o["next_gap"]=z["t"]-y["end"]
        if z["t"]<=y["end"]:o["reason"]="newer_onset_by_issue";out.append(o);continue
        if z["t"]-y["end"]>60:o["reason"]="next_late";out.append(o);continue
        if not z["valid"]:o["reason"]="next_invalid";out.append(o);continue
        k=reverse.get(z["id"]);o["mapped_target"]=k
        o["target_relation"]="unmatched" if k is None else ("same" if k==old["target"] else "different")
        if k is not None and a[k]["f"]!=z["f"]:o["reason"]="target_role_discordance";out.append(o);continue
        o.update(reason="scoreable",h=int(z["f"]==1 and z["t"]-y["end"]<=5));out.append(o)
    return out

def audio(a,cases):
    g=defaultdict(list)
    for r in a[:218]:
        assert r["tag"]=="sw061b" and r["t"] is not None and r["stated"] is not None and r["stated"]>0
        g[r["tag"]].append((r["t"]-.5,r["t"]+r["stated"]+.5))
    joint={}
    for tag,rr in g.items():
        u=[]
        for st,en in sorted(rr):
            if u and st<=u[-1][1]:u[-1][1]=max(u[-1][1],en)
            else:u.append([st,en])
        joint[tag]=u
    out=[]
    for o in cases:
        r=a[o["anchor"]];start=r["end"];end=start+5
        dur=sum(max(0,min(en,end)-max(st,start)) for st,en in joint.get(r["tag"],[]))
        out.append(dict(anchor=o["anchor"],tag=r["tag"],known_mapped_seconds=dur,fully_mapped=dur>=5-1e-9))
    return out

def bound(cases,rows,scenario,omit=None):
    lookup={r["anchor"]:r for r in rows};c=[r for r in cases if r["date"]!=omit]
    dates=Counter(r["date"] for r in c);base=[];gain=[];fixed=0;changed=[]
    for r in c:
        h=lookup[r["anchor"]]["h"]
        if scenario=="A":
            if r["status"]=="retained":
                if h is None:h=r["y"]
                elif h!=r["y"]:changed.append(r["anchor"])
            else:h=None
        if h is not None:fixed+=1
        vals=[0,1] if h is None else [h]
        w=1/(len(dates)*dates[r["date"]])
        b=[2*w*(r["p0"]-v)**2 for v in vals];a=[2*w*(r["p1"]-v)**2 for v in vals]
        base.append(b);gain.append([u-v for u,v in zip(b,a)])
    abs_bounds=[sum(min(z) for z in gain),sum(max(z) for z in gain)]
    base_min=sum(min(z) for z in base)
    def root(fn):
        lo,hi=-1.,1.
        while fn(lo)<0:lo*=2
        while fn(hi)>0:hi*=2
        for _ in range(80):
            mid=(lo+hi)/2
            if fn(mid)>0:lo=mid
            else:hi=mid
        return (lo+hi)/2
    rel=None if base_min<=0 else [root(lambda r:sum(fn(g-r*b for g,b in zip(gg,bb)) for gg,bb in zip(gain,base))) for fn in (min,max)]
    return dict(n=len(c),dates=len(dates),fixed=fixed,flexible=len(c)-fixed,replaced_retained=changed,
                gain=abs_bounds,relative=rel,min_baseline=base_min)

def summaries(rows):
    d=defaultdict(Counter)
    for r in rows:
        k=r["date"];d[k]["cases"]+=1;d[k][r["reason"]]+=1
        if r["h"] is not None:
            d[k]["H"+str(r["h"])]+=1
            if r["old_h"] is not None and r["old_h"]!=r["h"]:d[k]["disagreements"]+=1
    return dict(reasons=dict(Counter(r["reason"] for r in rows)),
        retained_pairs=dict(Counter(str(r["old_h"])+"→"+str(r["h"]) for r in rows if r["status"]=="retained" and r["h"] is not None)),
        scoreable_pairs=dict(Counter(str(r["old_h"])+"→"+str(r["h"]) for r in rows if r["h"] is not None)),
        rec_calibrated_scoreable=sum(r["h"] is not None and r.get("rec_calibrated",False) for r in rows),
        by_date={k:dict(v) for k,v in sorted(d.items())})

def main(s19,s01,bpath):
    assert hashlib.sha256(Path(bpath).read_bytes()).hexdigest()==B_SHA
    obj=json.load(open(bpath));cases=obj["case_predictions"];a,dates=read(s19,19);b,_=read(s01,1)
    report={"sources":{"S19A":M["SHA"],"S01":S01_SHA,"predictions":B_SHA},"raw_rows":[len(a),len(b)],"tolerances":{}}
    for ms in (.5,1.,2.):
        links,fwd,back=link(a,b,dates,ms/1000);rows=evaluate(a,b,links,fwd,back,cases)
        report["tolerances"][str(ms)]=dict(mutual_links=len(links),link_sha256=hash_links(links),summary=summaries(rows),cases=rows)
        if ms==1.:
            report["bounds"]={s+("_omit_largest" if omit else ""):bound(cases,rows,s,omit) for s in ("A","B") for omit in (None,obj["largest_date"])}
    cov=audio(a,cases);report["audio_placement"]={"cases":cov,"any":sum(r["known_mapped_seconds"]>0 for r in cov),"full":sum(r["fully_mapped"] for r in cov)}
    print(json.dumps(report,sort_keys=True,indent=2,allow_nan=False))
if __name__=="__main__":main(*sys.argv[1:])
