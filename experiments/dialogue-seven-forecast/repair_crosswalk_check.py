"""Independent SQL link and issue-window/return query, direct ridge and scalar gain check."""
import csv,hashlib,json,math,runpy,sqlite3,sys
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
Q=runpy.run_path(str(Path(__file__).with_name("opener_crosswalk.py")));M=Q["M"]
VIEWS=("s19_rec","s19_tag","s01_rec","s01_tag")
def main(s19,s01,res,path):
    a,dates=Q["read"](s19,19);b,_=Q["read"](s01,1);out=json.load(open(path));old=json.load(open(res))["endpoints"]["repair"]
    with open(s19,newline="") as f:types=[r["guy_coda_type"] for r in csv.DictReader(f)]
    runs,_,_=M["load"](s19);cases,_=M["build"](runs);rr=cases["repair"];ix={r["anchor"]:r for r in rr}
    assert hashlib.sha256(json.dumps(sorted((r["anchor"],r["target_id"]) for r in rr),separators=(",",":")).encode()).hexdigest()==old["case_sha256"]
    primary=out["tolerances"]["1.0"]["rows"];by={r["anchor"]:r for r in primary}
    cue={}
    for _,run in runs:
        for i,z in enumerate(run):
            if z["id"] in ix:
                cue[z["id"]]=[u["id"] for u in run[i+1:] if u["f"]==0 and u["end"]<=z["end"]+2.95]
    checks=0;err=0.
    def close(x,y):
        nonlocal checks,err
        e=abs(float(x)-float(y));err=max(err,e);checks+=1;assert e<1e-9,(x,y)
    day=np.array([r["date"] for r in rr]);Y=np.eye(2)[[r["y"] for r in rr]]
    for m in (0,1):
        X=np.array([z["base"]+(z["extra"] if m else []) for z in rr])
        for d in sorted(set(day)):
            train=day!=d;test=~train;nt=Counter(day[train]);w=np.array([1/nt[x] for x in day[train]],float);w/=sum(w)
            mu=np.average(X[train],weights=w,axis=0);sd=np.sqrt(np.average((X[train]-mu)**2,weights=w,axis=0));sd[sd<1e-12]=1
            A=np.column_stack((np.ones(sum(train)),(X[train]-mu)/sd));C=np.column_stack((np.ones(sum(test)),(X[test]-mu)/sd))
            lam=np.column_stack((np.zeros(X.shape[1]),np.eye(X.shape[1])))*np.sqrt(.1)
            beta=np.linalg.lstsq(np.vstack((A*np.sqrt(w[:,None]),lam)),np.vstack((Y[train]*np.sqrt(w[:,None]),np.zeros((X.shape[1],2)))),rcond=None)[0]
            p=np.clip(C@beta,0,1);den=p.sum(axis=1,keepdims=True);p=np.divide(p,den,out=np.full_like(p,.5),where=den>0)
            for j,row in zip(np.flatnonzero(test),p):close(row[1],by[rr[j]["anchor"]]["p"][m])
    db=sqlite3.connect(":memory:")
    for table,data in (("a",a),("b",b)):
        db.execute(f"create table {table}(id int primary key,tag text,rec text,t real,e real,n int,f int,good int)")
        db.executemany(f"insert into {table} values (?,?,?,?,?,?,?,?)",[(z["id"],z["tag"],z["rec"],z["t"],z.get("end"),z.get("n"),z.get("f"),int(z["valid"])) for z in data])
        db.execute(f"create index {table}_ord on {table}(tag,t,id)");db.execute(f"create index {table}_shape on {table}(tag,n,t)")
    checked=0;states={}
    for ms in (.5,1.,2.):
        tol=ms/1000;fw=defaultdict(list);rev=defaultdict(list)
        for i,j in db.execute("select a.id,b.id from a join b on a.tag=b.tag and a.n=b.n where a.good=1 and b.good=1 and abs(a.t-b.t)<=?",(tol,)):
            if len(dates[a[i]["tag"]])==1 and all(abs(x-y)<=tol for x,y in zip(a[i]["g"],b[j]["g"])):fw[i].append(j);rev[j].append(i)
        mp={i:js[0] for i,js in fw.items() if len(js)==1 and len(rev[js[0]])==1};back={j:i for i,j in mp.items()}
        rec=out["tolerances"][str(ms)];assert Q["hash_links"](mp)==rec["link_sha256"] and len(mp)==rec["links"]
        rows=rec.get("rows",primary)
        db.execute("drop table if exists links");db.execute("create table links(a int primary key,b int unique)");db.executemany("insert into links values (?,?)",mp.items())
        ct=Counter()
        for row in rows:
            i=row["anchor"];aa=a[i];j=mp.get(i)
            assert ix[i]["target_id"]==row["target"] and ix[i]["y"]==row["y"] and cue[i]==row["cue"] and j==row["s01_anchor"]
            why=None
            if j is None:why="ambiguous_anchor" if fw.get(i) else "no_anchor_link"
            else:
                bb=b[j];role=[]
                for same in (0,1):
                    rs=db.execute("""select a.f,b.f from links l join a on l.a=a.id join b on l.b=b.id
                    where a.tag=? and a.e<=? and b.e<=? and (?=0 or b.rec=?)""",(aa["tag"],aa["t"]-.05,bb["t"]-.05,same,bb["rec"])).fetchall()
                    role.append([sum(x==0 for x,y in rs),sum(x==1 for x,y in rs),sum(x!=y for x,y in rs)])
                assert role==[row["prior_tag"],row["prior_rec"]];c,d=role
                assert row["strict_rec"]==bool(d[0] and d[1] and not d[2] and bb["f"]==1)
                if not(c[0] and c[1] and not c[2] and bb["f"]==1):why="prior_role_credit_failed"
            for v in VIEWS:
                alt=v.startswith("s01");q=row[v];checked+=1
                if alt and why:
                    assert q==dict(cue_reason=why,target_reason="cue_unresolved");continue
                anc=b[j] if alt else aa;tab="b" if alt else "a";base=(anc["tag"],int(v.endswith("rec")),anc["rec"]);where="tag=? and (?=0 or rec=?)"
                if db.execute(f"select count(*) from {tab} where {where} and t is null",base).fetchone()[0]:
                    assert q==dict(cue_reason="invalid_group_clock",target_reason="cue_unresolved");continue
                t,e=anc["t"],anc["end"];issue=e+3
                prior=db.execute(f"select count(*) from {tab} where {where} and (t<? or (t=? and id<?)) and good=1 and e>?",(*base,t,t,anc["id"],t-.05)).fetchone()[0]
                assert q["prior_close"]==prior
                suffix=db.execute(f"select id,t,e,f,n,good from {tab} where {where} and (t>? or (t=? and id>?)) and t<=? order by t,id",(*base,t,t,anc["id"],e+30)).fetchall()
                prefix=[r for r in suffix if r[1]<issue+.05];future=[r for r in suffix if r[1]>=issue+.05]
                maps=lambda k:back.get(k) if alt else k
                def scan(seq,previous,at_issue):
                    completed=[]
                    for k,st,en,f,n,good in seq:
                        m=maps(k)
                        if not good:reason="invalid_row"
                        elif st-previous<.05:reason="near_or_overlap"
                        elif m is not None and a[m]["f"]!=f:reason="role_discordance"
                        elif at_issue and en>issue-.05:reason="issue_guard"
                        elif at_issue and f==1:reason="focal_return_before_issue"
                        elif not at_issue and f==1:return "scoreable",k,completed,previous
                        else:completed.append(k);previous=en;continue
                        return reason,k,completed,previous
                    return ("scoreable" if at_issue else "no_later_focal_in_window"),None,completed,previous
                reason,k,heard,last=scan(prefix,e,True);assert reason==q["cue_reason"]
                if reason!="scoreable":assert q["cue_blocker"]==k and q["target_reason"]=="cue_unresolved";continue
                mapped=list(map(maps,heard));assert heard==q["cue_ids"] and mapped==q["cue_mapped"]
                assert q["cue_relation"]==("unmatched" if None in mapped else "same" if mapped==cue[i] else "different")
                reason,k,_,_=scan(future,last,False);assert q["target_reason"]==reason
                if reason=="scoreable":
                    m=maps(k);assert k==q["target"] and m==q["target_mapped"]
                    assert q["target_relation"]==("unmatched" if m is None else "same" if m==row["target"] else "different")
                    assert q["linked_y"]==(None if m is None else int(types[i]==types[m]))
                    z=next(z for z in future if z[0]==k);close(z[1]-e,q["target_gap"]);assert z[4]==q["target_count"]
                elif k is not None:assert q["target_blocker"]==k
                ct[v]+=1
        states[str(ms)]=dict(ct)
    for k,s in out["scores"].items():
        rr=[r for r in primary if not k.endswith("omit_largest") or r["date"]!=out["largest"]]
        if not k.startswith("full"):rr=[r for r in rr if r["s01_rec"].get("linked_y") is not None]
        if k.startswith("same_cue"):rr=[r for r in rr if r["s01_rec"]["cue_relation"]=="same"]
        n=Counter(r["date"] for r in rr);assert len(rr)==s["n"] and len(n)==s["dates"]
        g=[];lo=[];hi=[]
        for r in rr:
            p0,p1=r["p"];w=2/(n[r["date"]]*len(n));y=r["y"];h=r["s01_rec"].get("linked_y")
            change=lambda u:w*((p0-u)**2-(p1-u)**2)
            g.append(change(y));poss=[change(h)] if h is not None else [change(0),change(1)]
            lo.append(min(poss));hi.append(max(poss))
        close(sum(g),s["gain"]);close(sum(lo),s["bounds"][0]);close(sum(hi),s["bounds"][1])
    print(json.dumps(dict(checked_views=checked,numeric_checks=checks,max_error=err,scoreable_path_checks=states),sort_keys=True))
if __name__=="__main__":main(*sys.argv[1:])
