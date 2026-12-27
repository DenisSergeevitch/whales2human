"""SQL prior-risk set and independent scalar feature and crosswalk verification."""
import sys,json,math,sqlite3,runpy,hashlib
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
Q=runpy.run_path(str(Path(__file__).with_name("opener_crosswalk.py")));M=Q["M"]
def main(s19,s01,res,path):
    out=json.load(open(path));runs,_,_=M["load"](s19);cases,_=M["build"](runs)
    old=json.load(open(res))["endpoints"]["content"]["case_sha256"]
    assert hashlib.sha256(json.dumps(sorted((r["anchor"],r["target_id"]) for r in cases["content"]),separators=(",",":")).encode()).hexdigest()==old
    db=sqlite3.connect(":memory:")
    db.execute("create table run(id int primary key, ri int,pos int,date text,rec text,t real,e real,f int,role int,typ text,n int,dur real,first real)")
    for ri,(g,run) in enumerate(runs):
        db.executemany("insert into run values(?,?,?,?,?,?,?,?,?,?,?,?,?)",[(z["id"],ri,j,g[0],g[2],z["t"],z["end"],z["f"],z["role"],z["typ"],z["n"],z["dur"],z["first"]) for j,z in enumerate(run)])
    db.execute("create index run_order on run(ri,pos)")
    def record(row):
        return dict(zip(("id","ri","pos","date","rec","t","e","f","role","typ","n","dur","first"),row))
    old={r["anchor"]:r for r in out["rows"]};seen=set();features=0;excluded=0;maxerr=0.
    def close(x,y):
        nonlocal features,maxerr
        w=abs(x-y);features+=1;maxerr=max(maxerr,w);assert w<1e-10,(x,y)
    for row in db.execute("select * from run order by id"):
        a=record(row);cs=db.execute("""select * from run x where ri=? and pos<? and e>=? and role<>? and not exists(select 1 from run y where y.ri=x.ri and y.role=x.role and y.pos>x.pos and y.pos<?) order by pos desc limit 2""",(a["ri"],a["pos"],a["e"]-60,a["role"],a["pos"])).fetchall()
        if len(cs)<2:excluded+=1;assert a["id"] not in old;continue
        b,c=map(record,cs);r=old[a["id"]];seen.add(a["id"]);assert (b["id"],c["id"])==(r["b"],r["c"])
        assert (r["date"],r["rec"],r["focal"])==(a["date"],a["rec"],a["f"])
        roles=db.execute("select count(distinct role) from run where ri=? and pos<? and e>=? and role<>?",(a["ri"],a["pos"],a["e"]-60,a["role"])).fetchone()[0];assert roles+1==r["role_count"]
        p,q=map(record,db.execute("select * from run where ri=? and pos in (?,?) order by pos",(a["ri"],a["pos"]-2,a["pos"]-1)).fetchall())
        assert (p["id"],q["id"])==(r["p"],r["q"])
        nr=db.execute("select * from run where ri=? and pos=?",(a["ri"],a["pos"]+1)).fetchone()
        if nr is None:outcome="no_later_row"
        else:
            y=record(nr);delta=y["t"]-a["e"]
            if delta<.05 or delta>10:outcome="outside_gap"
            else:
                role=y["role"];outcome={a["role"]:"A",b["role"]:"B",c["role"]:"C"}.get(role,"other")
                assert y["id"]==r["target"] and r["third"]==(role!=a["role"] and role!=q["role"])
        assert outcome==r["outcome"]
        if min(p["e"],q["e"])<a["e"]-60:assert r["grammar"]=="older_slot_outside_window";continue
        temp=[db.execute("select * from run where ri=? and pos<? and e>=? and role=? order by pos desc limit 1",(a["ri"],p["pos"],a["e"]-60,z["role"])).fetchone() for z in (b,c)]
        if None in temp:assert r["grammar"]=="missing_older_template";continue
        bt,ct=map(record,temp);assert r["grammar"]=="eligible" and (bt["id"],ct["id"])==(r["bt"],r["ct"])
        def count(z):return db.execute("select count(*) from run where ri=? and pos<? and e>=? and role=?",(a["ri"],a["pos"],a["e"]-60,z["role"])).fetchone()[0]
        def trans(z):return db.execute("""select count(*) from run u join run v on u.ri=v.ri and v.pos=u.pos+1 where u.ri=? and v.pos<? and min(u.e,v.e)>=? and u.role=? and v.role=? and v.t-u.e>=.05 and v.t-u.e<=10""",(a["ri"],a["pos"],a["e"]-60,a["role"],z["role"])).fetchone()[0]
        pop=db.execute("select count(*) from run where ri=? and pos<? and e>=?",(a["ri"],a["pos"],a["e"]-60)).fetchone()[0]
        x=[math.log((1+a["e"]-c["e"])/(1+a["e"]-b["e"])),math.log((1+count(c))/(1+count(b))),math.log((1+trans(c))/(1+trans(b))),c["f"]-b["f"],a["f"],math.log1p(a["t"]-q["e"]),math.log1p(pop)]
        def v(z,k):return [int(z["typ"]==k["typ"]),int(z["n"]==k["n"]),-abs(math.log(z["dur"])-math.log(k["dur"])),-abs(math.log(z["first"])-math.log(k["first"]))]
        def diff(k):return [u-w for u,w in zip(v(ct,k),v(bt,k))]
        x+=diff(a);u,w=diff(p),diff(q);x += [s+t for s,t in zip(u,w)];x += [int(z["role"]==c["role"])-int(z["role"]==b["role"]) for z in (p,q)]
        z=[t-s for s,t in zip(u,w)]
        for p0,p1 in zip(x,r["base"]):close(p0,p1)
        for p0,p1 in zip(z,r["order"]):close(p0,p1)
    assert seen==set(old) and excluded==out["exclusions"]["fewer_than_two_recent_other_roles"]
    assert len(old)+excluded==out["exclusions"]["clean_anchors"]
    cohorts={"all":list(old.values()),"primary":[r for r in old.values() if r["rec"]!="sw061b00"],"focal":[r for r in old.values() if r["rec"]!="sw061b00" and r["focal"]]}
    for k,rr in cohorts.items():
        n=defaultdict(Counter)
        for r in rr:
            d=n[r["date"]];d["anchors"]+=1;d[r["outcome"]]+=1;d["grammar_"+r["grammar"]]+=1
            if r.get("third"):d["third_mark"]+=1
            if r["grammar"]=="eligible":d["grammar_"+r["outcome"]]+=1
        assert {k:dict(v) for k,v in n.items()}==out["summary"][k]["by_date"]
        cc=[r for r in rr if r["grammar"]=="eligible" and r["outcome"] in ("B","C")];dd=Counter(r["date"] for r in cc)
        s=out["scores"][k];assert len(cc)==s["n"] and len(dd)==s["dates"] and dict(Counter(r["outcome"] for r in cc))==s["labels"]
        assert s["verdict"]=="insufficient score-entry support" and (len(cc)<20 or len(dd)<6)
    a,dates=Q["read"](s19,19);b,_=Q["read"](s01,1)
    for tab,rs in (("a",a),("b",b)):
        db.execute(f"create table {tab}(id int primary key,tag text,rec text,t real,e real,n int,f int,role int,good int)")
        db.executemany(f"insert into {tab} values(?,?,?,?,?,?,?,?,?)",[(z["id"],z["tag"],z["rec"],z["t"],z.get("end"),z.get("n"),z.get("f"),z.get("role"),int(z["valid"])) for z in rs])
        db.execute(f"create index {tab}_shape on {tab}(tag,n,t)");db.execute(f"create index {tab}_ord on {tab}(tag,rec,t,id)")
    primary=out["tolerances"]["1.0"]["rows"];checks=0;sequence_checks=0
    for ms in (.5,1.,2.):
        tol=ms/1000;fw=defaultdict(list);rev=defaultdict(list)
        for i,j in db.execute("select a.id,b.id from a join b on a.tag=b.tag and a.n=b.n where a.good=1 and b.good=1 and abs(a.t-b.t)<=?",(tol,)):
            if len(dates[a[i]["tag"]])==1 and all(abs(x-y)<=tol for x,y in zip(a[i]["g"],b[j]["g"])):fw[i].append(j);rev[j].append(i)
        mp={i:v[0] for i,v in fw.items() if len(v)==1 and len(rev[v[0]])==1};s=out["tolerances"][str(ms)];assert Q["hash_links"](mp)==s["link_sha256"] and len(mp)==s["links"]
        db.execute("drop table if exists links");db.execute("create table links(a int primary key,b int unique)");db.executemany("insert into links values(?,?)",mp.items())
        zs=s.get("rows",primary)
        assert [z["anchor"] for z in zs]==[i for i in sorted(old) if old[i]["outcome"] in ("B","C")]
        for z in zs:
            i=z["anchor"];r=old[i];ids=[i,r["b"],r["c"]];m=[mp.get(k) for k in ids];assert m==z["mapped"];target=mp.get(r["target"]);assert target==z["mapped_target"];checks+=1
            if m[0] is None:why="no_anchor_link"
            else:
                aa=a[i];bb=b[m[0]];role=[]
                for same in (0,1):
                    rs=db.execute("""select a.f,b.f from links l join a on a.id=l.a join b on b.id=l.b where a.tag=? and a.e<=? and b.e<=? and (?=0 or b.rec=?)""",(aa["tag"],aa["t"]-.05,bb["t"]-.05,same,bb["rec"])).fetchall()
                    role.append([sum(x==0 for x,y in rs),sum(x==1 for x,y in rs),sum(x!=y for x,y in rs)])
                cc,dd=role;assert role==[z["prior_tag"],z["prior_rec"]];assert z["strict_rec"]==bool(dd[0] and dd[1] and not dd[2] and bb["f"]==aa["f"])
                if not(cc[0] and cc[1] and not cc[2] and bb["f"]==aa["f"]):why="prior_role_credit_failed"
                elif None in m:why="candidate_link_missing"
                elif len({b[k]["rec"] for k in m})!=1:why="candidate_different_rec"
                elif any(a[k]["f"]!=b[l]["f"] for k,l in zip(ids,m)):why="candidate_focal_discordance"
                elif len({b[k]["role"] for k in m})!=3:why="role_partition_collapsed"
                elif target is None:why="target_link_missing"
                elif db.execute("select count(*) from b where tag=? and rec=? and t is null",(bb["tag"],bb["rec"])).fetchone()[0]:why="invalid_group_clock"
                else:
                    nxt=db.execute("select id from b where tag=? and rec=? and (t>? or (t=? and id>?)) order by t,id limit 1",(bb["tag"],bb["rec"],bb["t"],bb["t"],bb["id"])).fetchone()
                    if nxt!=(target,):why="not_immediate_target"
                    elif b[target]["t"]-bb["end"]<.05 or b[target]["t"]-bb["end"]>10:why="target_gap"
                    elif a[r["target"]]["f"]!=b[target]["f"] or b[target]["role"]!=b[m[1 if r["outcome"]=="B" else 2]]["role"]:why="target_role_disagreement"
                    else:why="scoreable"
            assert why==z["reason"]
            if r["grammar"]=="eligible":
                sequence_checks+=1;ids+=[r[k] for k in ("p","q","bt","ct")];m=[mp.get(k) for k in ids];assert m==z["sequence_mapped"]
                if why!="scoreable":swhy=why
                elif None in m:swhy="sequence_link_missing"
                elif len({b[k]["rec"] for k in m})!=1:swhy="sequence_different_rec"
                elif any(a[k]["f"]!=b[l]["f"] for k,l in zip(ids,m)):swhy="sequence_focal_discordance"
                elif any(len({b[l]["role"] for k,l in zip(ids,m) if a[k]["role"]==ar})!=1 for ar in {a[k]["role"] for k in ids}) or len({a[k]["role"] for k in ids})!=len({b[l]["role"] for l in m}):swhy="sequence_role_partition_disagreement"
                elif not(max(b[m[5]]["t"],b[m[6]]["t"])<b[m[3]]["t"]<b[m[4]]["t"]<bb["t"]):swhy="sequence_order_disagreement"
                else:swhy="scoreable"
                assert swhy==z["sequence_reason"]
    print(json.dumps(dict(clean_anchors=len(old)+excluded,risk_anchors=len(old),feature_checks=features,max_feature_error=maxerr,conditional_crosswalk_checks=checks,sequence_crosswalk_checks=sequence_checks,score_fits=0),sort_keys=True))
if __name__=="__main__":main(*sys.argv[1:])
