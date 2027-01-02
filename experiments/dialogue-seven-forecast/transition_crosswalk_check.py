"""Independent SQL successor query, direct ridge and scalar bound check."""
import hashlib,json,math,runpy,sqlite3,sys
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
Q=runpy.run_path(str(Path(__file__).with_name("opener_crosswalk.py")))
M=Q["M"]
TASKS=("ending","turn","timing","content")
VIEWS=("s19_rec","s19_tag","s01_rec","s01_tag")

def scalar_label(v,k):
    if v["reason"]!="scoreable":return None,v["reason"]
    g=v["gap"]
    if k=="ending":return int(g>=5),"eligible"
    if g>10:return None,"ineligible_gap_gt10"
    if k=="turn":return v["f"],"eligible"
    if v["f"]==0:return None,"ineligible_nonfocal"
    return (int(g<=2) if k=="timing" else v["count"]),"eligible"

def main(s19,s01,res,path):
    a,dates=Q["read"](s19,19);b,_=Q["read"](s01,1);r=json.load(open(path));old=json.load(open(res))
    runs,_,_=M["load"](s19);cases,_=M["build"](runs)
    ix={k:{z["anchor"]:z for z in cases[k]} for k in TASKS}
    error=0.;checks=0
    def close(x,y,tol=1e-9):
        nonlocal error,checks
        g=abs(float(x)-float(y));error=max(error,g);checks+=1;assert g<tol,(x,y)
    # Direct augmented weighted least-squares, independently centered and standardized.
    for k in TASKS:
        rr=cases[k];pairs=sorted((z["anchor"],z["target_id"]) for z in rr)
        assert hashlib.sha256(json.dumps(pairs,separators=(",",":")).encode()).hexdigest()==old["endpoints"][k]["case_sha256"]
        if k=="content":continue
        day=np.array([z["date"] for z in rr]);Y=np.eye(2)[[z["y"] for z in rr]]
        for m in (0,1):
            X=np.array([z["base"]+(z["extra"] if m else []) for z in rr])
            for d in sorted(set(day)):
                train=day!=d;test=~train;nt=Counter(day[train]);w=np.array([1/nt[x] for x in day[train]],float);w/=sum(w)
                mu=np.average(X[train],weights=w,axis=0);sd=np.sqrt(np.average((X[train]-mu)**2,weights=w,axis=0));sd[sd<1e-12]=1
                A=np.column_stack((np.ones(sum(train)),(X[train]-mu)/sd))
                C=np.column_stack((np.ones(sum(test)),(X[test]-mu)/sd))
                lam=np.column_stack((np.zeros(X.shape[1]),np.eye(X.shape[1])))*np.sqrt(.1)
                beta=np.linalg.lstsq(np.vstack((A*np.sqrt(w[:,None]),lam)),np.vstack((Y[train]*np.sqrt(w[:,None]),np.zeros((X.shape[1],2)))),rcond=None)[0]
                p=np.clip(C@beta,0,1);den=p.sum(axis=1,keepdims=True);p=np.divide(p,den,out=np.full_like(p,.5),where=den>0)
                for j,row in zip(np.flatnonzero(test),p):close(row[1],r["predictions"][k][str(rr[j]["anchor"])][m])
    db=sqlite3.connect(":memory:")
    for table,data in (("a",a),("b",b)):
        db.execute(f"create table {table}(id int primary key,tag text,rec text,t real,e real,n int,f int,good int)")
        db.executemany(f"insert into {table} values (?,?,?,?,?,?,?,?)",[(z["id"],z["tag"],z["rec"],z["t"],z.get("end"),z.get("n"),z.get("f"),int(z["valid"])) for z in data])
        db.execute(f"create index {table}_ord on {table}(tag,t,id)")
        db.execute(f"create index {table}_shape on {table}(tag,n,t)")
    states={}
    for ms in (.5,1.,2.):
        tol=ms/1000;links=defaultdict(list);reverse=defaultdict(list)
        for i,j in db.execute("select a.id,b.id from a join b on a.tag=b.tag and a.n=b.n where a.good=1 and b.good=1 and abs(a.t-b.t)<=?",(tol,)):
            if len(dates[a[i]["tag"]])==1 and all(abs(x-y)<=tol for x,y in zip(a[i]["g"],b[j]["g"])):
                links[i].append(j);reverse[j].append(i)
        mp={i:js[0] for i,js in links.items() if len(js)==1 and len(reverse[js[0]])==1};back={j:i for i,j in mp.items()}
        report=r["tolerances"][str(ms)];assert Q["hash_links"](mp)==report["link_sha256"] and len(mp)==report["links"]
        rr=report["rows"] if "rows" in report else r["tolerances"]["1.0"]["rows"]
        db.execute("drop table if exists links");db.execute("create table links(a int primary key,b int unique)");db.executemany("insert into links values (?,?)",mp.items())
        rebuilt=[]
        for row in rr:
            i=row["anchor"];oldid=ix["ending"][i]["target_id"];aa=a[i];j=mp.get(i)
            assert oldid==row["target"] and j==row["s01_anchor"] and a[oldid]["n"]==row["original_count"]
            out={}
            if j is None:
                why="ambiguous_anchor" if links.get(i) else "no_anchor_link"
                for v in VIEWS[2:]:out[v]={"reason":why}
            else:
                bb=b[j]
                role=[]
                for same in (0,1):
                    rs=db.execute("""select a.f,b.f from links l join a on l.a=a.id join b on l.b=b.id
                       where a.tag=? and a.e<=? and b.e<=? and (?=0 or b.rec=?)""",(aa["tag"],aa["t"]-.05,bb["t"]-.05,same,bb["rec"])).fetchall()
                    role.append([sum(x==0 for x,y in rs),sum(x==1 for x,y in rs),sum(x!=y for x,y in rs)])
                assert role==[row["prior_tag"],row["prior_rec"]]
                c,d=role;assert row["strict_rec"]==bool(d[0] and d[1] and not d[2] and bb["f"]==0)
                if not(c[0] and c[1] and not c[2] and bb["f"]==0):
                    for v in VIEWS[2:]:out[v]={"reason":"prior_role_credit_failed"}
            for v in VIEWS:
                if v in out:continue
                alt=v.startswith("s01");tab="b" if alt else "a";anc=b[j] if alt else aa
                same=int(v.endswith("_rec"));base=(anc["tag"],same,anc["rec"])
                where="tag=? and (?=0 or rec=?)"
                if db.execute(f"select count(*) from {tab} where {where} and t is null",base).fetchone()[0]:
                    out[v]={"reason":"invalid_group_clock"};continue
                before=db.execute(f"""select count(*) from {tab} where {where}
                  and (t<? or (t=? and id<?)) and good=1 and e>?""",(*base,anc["t"],anc["t"],anc["id"],anc["t"]-.05)).fetchone()[0]
                z=db.execute(f"""select id,t,f,n,good from {tab} where {where}
                  and (t>? or (t=? and id>?)) order by t,id limit 1""",(*base,anc["t"],anc["t"],anc["id"])).fetchone()
                q={"prior_close":before}
                if z is None:q["reason"]="no_next_row"
                else:
                    zid,t,f,n,good=z;gap=t-anc["end"];q.update(target=zid,gap=gap)
                    if gap<.05:q["reason"]="near_or_overlap"
                    elif gap>60:q["reason"]="next_late"
                    elif not good:q["reason"]="next_invalid"
                    else:
                        k=back.get(zid) if alt else zid;rel="unmatched" if k is None else ("same" if k==oldid else "different")
                        q.update(mapped=k,relation=rel,f=f,count=n)
                        if k is not None:q["same_original_rec"]=a[k]["rec"]==aa["rec"]
                        q["reason"]="target_role_discordance" if k is not None and a[k]["f"]!=f else "scoreable"
                out[v]=q
            for v,q in out.items():
                assert set(q)==set(row[v]),(i,v,q,row[v])
                for k,val in q.items():
                    if k=="gap":close(val,row[v][k],1e-10)
                    else:assert val==row[v][k],(i,v,k,val,row[v][k])
            rebuilt.append((row,out))
        for task in TASKS:
            for v in VIEWS:
                why=Counter();rel=Counter();pairs=Counter();by=defaultdict(Counter);nmatch=Counter();st=Counter();flips=[];missing=[]
                for row,x in rebuilt:
                    anchor=row["anchor"]
                    if anchor not in ix[task]:continue
                    dc=by[row["date"]];dc["original"]+=1;h,rs=scalar_label(x[v],task);why[rs]+=1
                    if h is None:dc["unresolved"]+=1;missing.append(anchor);continue
                    dc["joint"]+=1;target=ix[task][anchor];z=x[v]
                    y=row["original_count"] if task=="content" else target["y"]
                    pairs[f"{y}->{h}"]+=1;rel[z["relation"]]+=1
                    nmatch["agree" if z["count"]==row["original_count"] else "disagree"]+=1
                    if h!=y:flips.append(anchor);dc["different_label"]+=1
                    if z["relation"]=="different":dc["different_target"]+=1
                    if z["relation"]=="unmatched":dc["unmatched_target"]+=1
                    if v.startswith("s01") and row.get("strict_rec",False):st["joint"]+=1;st["different_label"]+=h!=y
                s=report["summaries"][task][v]
                assert (dict(why),dict(rel),dict(pairs),dict(nmatch),dict(st),sorted(flips),sorted(missing))==(s["reasons"],s["relations"],s["original_to_alt"],s["click_count"],s["strict_rec"],s["differences"],s["unresolved"])
                assert {d:dict(c) for d,c in by.items()}==s["by_date"]
        states[str(ms)]={"anchors":len(rr),"views":len(rr)*len(VIEWS),"links":len(mp)}
        if ms==1:
            for task in TASKS[:3]:
                for name in ("full","omit_largest","joint","joint_omit_largest"):
                    z=r["scores"][task][name];rows=[]
                    for row,x in rebuilt:
                        a0=row["anchor"]
                        if a0 not in ix[task] or ("omit_largest" in name and row["date"]==r["largest"][task]):continue
                        y=ix[task][a0]["y"];h,_=scalar_label(x["s01_rec"],task)
                        if name.startswith("joint") and h is None:continue
                        p0,p1=r["predictions"][task][str(a0)];rows.append((row["date"],y,h,p0,p1))
                    dates2=Counter(d for d,*_ in rows);assert len(rows)==z["n"] and len(dates2)==z["dates"]
                    g0=[];g1=[];low=[];high=[]
                    for d,y,h,p0,p1 in rows:
                        w=2/(len(dates2)*dates2[d]);g0.append(w*(p0-y)**2);g1.append(w*(p1-y)**2)
                        possible=[w*((p0-z)**2-(p1-z)**2) for z in ((0,1) if h is None else (h,))]
                        low.append(min(possible));high.append(max(possible))
                    close(sum(g0),z["original_base"]);close(sum(g1),z["original_added"]);close(sum(g0)-sum(g1),z["original_gain"]);close(sum(low),z["bounds"][0]);close(sum(high),z["bounds"][1])
                    if all(h is not None for d,y,h,p0,p1 in rows):close(sum(low),z["alternate_gain"])
    print(json.dumps({"tolerances":states,"numeric_checks":checks,"max_absolute_difference":error,"verdict":"all match"},indent=2,sort_keys=True))
if __name__=="__main__":main(*sys.argv[1:])
