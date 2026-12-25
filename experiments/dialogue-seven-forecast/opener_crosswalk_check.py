"""Independent SQL time/count matching, role/no-later-row recount and bound verification."""
import json,math,sqlite3,sys,runpy,hashlib
from collections import Counter,defaultdict
from pathlib import Path
Q=runpy.run_path(str(Path(__file__).with_name("opener_crosswalk.py")))
def check(s19,s01,bpath,path):
    a,dates=Q["read"](s19,19);b,_=Q["read"](s01,1)
    obj=json.load(open(bpath));report=json.load(open(path));cases=obj["case_predictions"]
    db=sqlite3.connect(":memory:")
    for table,rr in [("retag",a),("dialogue",b)]:
        db.execute(f"create table {table}(id int primary key,tag text,rec text,t real,e real,n int,f int,good int)")
        db.executemany(f"insert into {table} values (?,?,?,?,?,?,?,?)",[(r["id"],r["tag"],r["rec"],r["t"],r.get("end"),r.get("n"),r.get("f"),int(r["valid"])) for r in rr])
        db.execute(f"create index {table}_idx on {table}(tag,n,t)")
        db.execute(f"create index {table}_rec on {table}(rec,t,id)")
    out={}
    for ms in (.5,1.,2.):
        tol=ms/1000
        # Query all same-tag/count time candidates (no role used in join).
        raw=defaultdict(list);rev=defaultdict(list)
        for i,j in db.execute("""select a.id,b.id from retag a join dialogue b on a.tag=b.tag and a.n=b.n
                                where a.good=1 and b.good=1 and abs(a.t-b.t)<=?""",(tol,)):
            if len(dates[a[i]["tag"]])==1 and all(abs(x-y)<=tol for x,y in zip(a[i]["g"],b[j]["g"])):
                raw[i].append(j);rev[j].append(i)
        links={i:js[0] for i,js in raw.items() if len(js)==1 and len(rev[js[0]])==1}
        dig=hashlib.sha256(json.dumps(sorted(links.items()),separators=(",",":")).encode()).hexdigest()
        rr=report["tolerances"][str(ms)];assert len(links)==rr["mutual_links"] and dig==rr["link_sha256"]
        db.execute("drop table if exists links")
        db.execute("create table links(a int primary key,b int unique)")
        db.executemany("insert into links values (?,?)",list(links.items()))
        by={r["anchor"]:r for r in rr["cases"]};status=Counter()
        for old in cases:
            i=old["anchor"];r=by[i];link=links.get(i);assert link==r["s01_anchor"]
            h=None;reason=None
            if link is None:reason="ambiguous_anchor" if raw.get(i) else "no_anchor_link"
            else:
                x,y=a[i],b[link]
                def c(rec):
                    rows=db.execute("""select a.f,b.f from links l join retag a on l.a=a.id join dialogue b on l.b=b.id
                        where a.tag=? and a.e<=? and b.e<=? and (?=0 or b.rec=?)""",(x["tag"],x["t"]-.05,y["t"]-.05,int(rec),y["rec"])).fetchall()
                    return [sum(af==0 for af,bf in rows),sum(af==1 for af,bf in rows),sum(af!=bf for af,bf in rows)]
                prior=c(False);prec=c(True)
                assert prior==r["prior_tag_credit"] and prec==r["prior_rec_credit"]
                assert r["rec_calibrated"]==bool(prec[0] and prec[1] and not prec[2] and y["f"]==0)
                if not(prior[0] and prior[1] and not prior[2] and y["f"]==0):reason="prior_role_credit_failed"
                elif db.execute("select count(*) from dialogue where rec=? and t is null",(y["rec"],)).fetchone()[0]:reason="invalid_rec_clock"
                else:
                    nx=db.execute("""select id,t,good,f from dialogue where rec=? and (t>? or (t=? and id>?)) order by t,id limit 1""",
                        (y["rec"],y["t"],y["t"],y["id"])).fetchone()
                    if nx is None:reason="no_next_row"
                    else:
                        z,t,good,f=nx;gap=t-y["end"];assert z==r["s01_target"] and abs(gap-r["next_gap"])<1e-10
                        if gap<=0:reason="newer_onset_by_issue"
                        elif gap>60:reason="next_late"
                        elif not good:reason="next_invalid"
                        else:
                            v=db.execute("select a from links where b=?",(z,)).fetchone()
                            n=v[0] if v else None
                            assert n==r["mapped_target"]
                            relation="unmatched" if n is None else ("same" if n==old["target"] else "different")
                            assert relation==r["target_relation"]
                            if n is not None and a[n]["f"]!=f:reason="target_role_discordance"
                            else:reason="scoreable";h=int(f==1 and gap<=5)
            assert (reason,h)==(r["reason"],r["h"]),(ms,i,reason,h,r)
            status[reason]+=1
        out[str(ms)]={"link_sha256":dig,"cases":len(cases),"reasons":dict(status)}
    # Verify all reported bound extrema independently by explicit scalar contributions.
    primary={r["anchor"]:r["h"] for r in report["tolerances"]["1.0"]["cases"]}
    residuals={}
    for s in ("A","B"):
        for omit in (None,obj["largest_date"]):
            name=s+("_omit_largest" if omit else "")
            z=report["bounds"][name];c=[r for r in cases if r["date"]!=omit];cnt=Counter(r["date"] for r in c);options=[]
            for r in c:
                h=primary[r["anchor"]]
                if s=="A":
                    h=(r["y"] if h is None else h) if r["status"]=="retained" else None
                vals=[0,1] if h is None else [h];q=[]
                for v in vals:
                    w=2/(len(cnt)*cnt[r["date"]]);b0=w*(r["p0"]-v)**2;b1=w*(r["p1"]-v)**2;q.append((b0,b0-b1))
                options.append(q)
            low=math.fsum(min(g for b,g in q) for q in options);high=math.fsum(max(g for b,g in q) for q in options)
            assert max(abs(low-z["gain"][0]),abs(high-z["gain"][1]))<1e-9
            residual=[]
            if z["relative"] is not None:
                for fn,k in [(min,0),(max,1)]:
                    val=math.fsum(fn(g-z["relative"][k]*b for b,g in q) for q in options)
                    assert abs(val)<1e-9;residual.append(val)
            residuals[name]={"absolute":[low,high],"fractional_residual":residual}
    out["bounds"]=residuals
    print(json.dumps(out,sort_keys=True,indent=2))
if __name__=="__main__":check(*sys.argv[1:])
