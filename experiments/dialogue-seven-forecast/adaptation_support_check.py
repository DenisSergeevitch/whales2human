"""SQL prior-pair, independent link and successor recount for adaptation-support audit."""
import hashlib,json,runpy,sqlite3,sys
from collections import Counter,defaultdict
from pathlib import Path
Q=runpy.run_path(str(Path(__file__).with_name("opener_crosswalk.py")));M=Q["M"]
def main(s19,s01,res,path):
    a,dates=Q["read"](s19,19);b,_=Q["read"](s01,1);report=json.load(open(path));parent=json.load(open(res))["endpoints"]
    runs,_,_=M["load"](s19);db=sqlite3.connect(":memory:")
    db.execute("create table run(id int primary key, grp int, ri int, pos int, t real,e real,f int,role int,date text,rec text)")
    gs={g:i for i,g in enumerate(sorted(set(g for g,_ in runs)))}
    for ri,(g,run) in enumerate(runs):
        db.executemany("insert into run values(?,?,?,?,?,?,?,?,?,?)",[(z["id"],gs[g],ri,j,z["t"],z["end"],z["f"],z["role"],g[0],g[2]) for j,z in enumerate(run)])
    db.execute("create index run_grp on run(grp,ri,pos)")
    db.execute("""create table pairs as select u.id caller,v.id ret,u.grp,u.ri,v.pos,v.e,u.role from run u join run v on u.ri=v.ri and v.pos=u.pos+1 where u.f=0 and v.f=1 and v.t-u.e<=10""")
    db.execute("create index pairs_grp on pairs(grp,ri,pos)")
    rows=[]
    for i,grp,ri,pos,t,e,f,role,date,rec in db.execute("""select * from run r where f=0 and exists(select 1 from run p where p.grp=r.grp and p.f=1 and ((p.ri<r.ri and p.e<=r.t-.05) or (p.ri=r.ri and p.pos<r.pos))) order by id"""):
        hs=db.execute("""select caller,ret,role from pairs where grp=? and ((ri<? and e<=?) or (ri=? and pos<?)) order by ri,pos""",(grp,ri,t-.05,ri,pos)).fetchall()
        history=[dict(caller=u,return_id=v,same=w==role) for u,v,w in hs]
        nxt=db.execute("select id,f,t from run where ri=? and pos=?",(ri,pos+1)).fetchone()
        content=bool(nxt and nxt[1]==1 and nxt[2]-e<=10);adapt=content and rec!="sw061b00" and {h["same"] for h in history}=={True,False}
        r=dict(anchor=i,date=date,rec=rec,history=history,parent_content=content,parent_adaptation=adapt)
        if content:r["target"]=nxt[0]
        rows.append(r)
    assert rows==report["rows"]
    for k in ("content","adaptation"):
        pairs=sorted((r["anchor"],r["target"]) for r in rows if r["parent_"+k])
        assert hashlib.sha256(json.dumps(pairs,separators=(",",":")).encode()).hexdigest()==parent[k]["case_sha256"]
    for name,s in report["support"].items():
        rr=[r for r in rows if (name.startswith("prefix") or r["parent_content"]) and ("exclude_sw061b00" not in name or r["rec"]!="sw061b00") and ("omit_largest" not in name or r["date"]!=report["largest"])]
        counts=defaultdict(Counter)
        for r in rr:
            c=counts[r["date"]];c["anchors"]+=1;c["h"+str(min(len(r["history"]),2))]+=1
            rel=set(h["same"] for h in r["history"]);c[{frozenset():"none",frozenset({True}):"same_only",frozenset({False}):"different_only",frozenset({True,False}):"both"}[frozenset(rel)]]+=1
        assert {k:dict(v) for k,v in counts.items()}==s["by_date"]
        assert sum(d["h2"]>0 for d in counts.values())==s["ceiling_dates"]
    for tab,rs in (("a",a),("b",b)):
        db.execute(f"create table {tab}(id int primary key,tag text,rec text,t real,e real,n int,f int,role int,good int)")
        db.executemany(f"insert into {tab} values(?,?,?,?,?,?,?,?,?)",[(z["id"],z["tag"],z["rec"],z["t"],z.get("end"),z.get("n"),z.get("f"),z.get("role"),int(z["valid"])) for z in rs])
        db.execute(f"create index {tab}_shape on {tab}(tag,n,t)");db.execute(f"create index {tab}_ord on {tab}(tag,rec,t,id)")
    primary=report["tolerances"]["1.0"]["rows"];checks=0;pairchecks=0;results={}
    for ms in (.5,1.,2.):
        tol=ms/1000;fw=defaultdict(list);rev=defaultdict(list)
        for i,j in db.execute("select a.id,b.id from a join b on a.tag=b.tag and a.n=b.n where a.good=1 and b.good=1 and abs(a.t-b.t)<=?",(tol,)):
            if len(dates[a[i]["tag"]])==1 and all(abs(x-y)<=tol for x,y in zip(a[i]["g"],b[j]["g"])):fw[i].append(j);rev[j].append(i)
        mp={i:v[0] for i,v in fw.items() if len(v)==1 and len(rev[v[0]])==1};s=report["tolerances"][str(ms)];assert Q["hash_links"](mp)==s["link_sha256"] and len(mp)==s["links"]
        db.execute("drop table if exists links");db.execute("create table links(a int primary key,b int unique)");db.executemany("insert into links values(?,?)",mp.items())
        zs=s.get("rows",primary);results[str(ms)]={}
        def successor(u,v):
            if db.execute("select count(*) from b where tag=? and rec=? and t is null",(u["tag"],u["rec"])).fetchone()[0]:return "invalid_group_clock"
            nxt=db.execute("select id from b where tag=? and rec=? and (t>? or (t=? and id>?)) order by t,id limit 1",(u["tag"],u["rec"],u["t"],u["t"],u["id"])).fetchone()
            if nxt!=(v["id"],):return "not_immediate"
            if v["t"]-u["end"]<.05 or v["t"]-u["end"]>10:return "gap"
            return "scoreable"
        for r,z in zip(rows,zs):
            i=r["anchor"];j=mp.get(i);assert j==z["s01_anchor"] and i==z["anchor"];checks+=1
            if j is None:why="ambiguous_anchor" if fw.get(i) else "no_anchor_link"
            else:
                aa=a[i];bb=b[j];role=[]
                for same in (0,1):
                    rs=db.execute("""select a.f,b.f from links l join a on a.id=l.a join b on b.id=l.b where a.tag=? and a.e<=? and b.e<=? and (?=0 or b.rec=?)""",(aa["tag"],aa["t"]-.05,bb["t"]-.05,same,bb["rec"])).fetchall()
                    role.append([sum(x==0 for x,y in rs),sum(x==1 for x,y in rs),sum(x!=y for x,y in rs)])
                assert role==[z["prior_tag"],z["prior_rec"]];c,d=role
                assert z["strict_rec"]==bool(d[0] and d[1] and not d[2] and not bb["f"])
                why=None if c[0] and c[1] and not c[2] and not bb["f"] else "prior_role_credit_failed"
            assert z["anchor_reason"]==(why or "scoreable");alt=set();orig=set()
            for h,p in zip(r["history"],z["pairs"]):
                u=mp.get(h["caller"]);v=mp.get(h["return_id"]);pairchecks+=1
                assert (u,v)==(p["mapped_caller"],p["mapped_return"]) and (h["caller"],h["return_id"])==(p["caller"],p["return_id"])
                if why:reason=why
                elif u is None or v is None:reason="pair_link_missing"
                elif b[u]["f"] or not b[v]["f"]:reason="pair_role_discordance"
                elif not (b[u]["rec"]==b[v]["rec"]==bb["rec"]):reason="different_rec"
                elif b[v]["end"]>bb["t"]-.05:reason="not_prior"
                else:reason=successor(b[u],b[v])
                assert p["reason"]==reason
                if reason=="scoreable":
                    same=b[u]["role"]==bb["role"];assert same==p["alt_same"];orig.add(h["same"]);alt.add(same)
            if r["parent_content"]:
                k=mp.get(r["target"]);assert k==z["s01_target"]
                if why:reason=why
                elif k is None:reason="target_link_missing"
                elif not b[k]["f"]:reason="target_role_discordance"
                elif b[k]["rec"]!=bb["rec"]:reason="different_rec"
                else:reason=successor(bb,b[k])
                assert reason==z["target_reason"]
                if reason=="scoreable" and r["rec"]!="sw061b00" and len(orig)==len(alt)==2:results[str(ms)][i]=True
        assert len(results[str(ms)])==s["summary"]["content"]["totals"]["both_joint_target_both_exports"]
    print(json.dumps(dict(prefix_rows=len(rows),history_pairs=sum(len(r["history"]) for r in rows),anchor_checks=checks,history_checks=pairchecks,eligible_both={k:sorted(v) for k,v in results.items()},support_tables=len(report["support"])),sort_keys=True))
if __name__=="__main__":main(*sys.argv[1:])
