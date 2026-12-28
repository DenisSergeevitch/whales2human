"""Independent SQL screen with separate interval/anchor query and scalar counts."""
import csv,datetime,hashlib,json,math,sqlite3,sys
from collections import Counter,defaultdict
from pathlib import Path
import runpy
M=runpy.run_path(str(Path(__file__).with_name("cases.py")))
def sql_rows(path,sens):
    db=sqlite3.connect(":memory:")
    db.execute("create table marks(id integer,date text,tag text,rec text,bout text,t real,e real,f int,n int,ok int)")
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==M["SHA"]
    with open(path,newline="") as fh:
        for i,r in enumerate(csv.DictReader(fh)):
            date=(datetime.date(int(r["Date"][-4:]),1,1)+datetime.timedelta(days=int(r["Tag"][2:5])-1)).isoformat()
            t=float(r["TsTo"]);e=None;f=None;n=None;ok=0
            try:
                f=int(float(r["Focal"]));n=int(r["nClicks"]);role=int(r["Whale"]);g=[float(r["ICI%d"%j]) for j in range(1,n)]
                d=sum(g);s=float(r["Duration"])
                ok=int(2<=n<=41 and f in (0,1) and (f==1)==(role==1) and all(math.isfinite(x) and x>0 for x in g)
                       and math.isfinite(t) and math.isfinite(s) and s>0 and abs(s-d)<=.01 and r["guy_coda_type"] in M["TYPES"])
                e=t+d if ok else None
            except (ValueError,KeyError,OverflowError):pass
            db.execute("insert into marks values (?,?,?,?,?,?,?,?,?,?)",(i,date,r["Tag"],r["REC"],r["Bout"],t,e,f,n,ok))
    db.execute("""create table chosen as
    with tally as (select date,tag,count(*) n from marks where tag not in ('sw106a','sw133b') group by date,tag),
    ranks as (select date,tag,row_number() over(partition by date order by n desc,tag) r from tally)
    select m.* from marks m join ranks r on r.date=m.date and r.tag=m.tag and r.r=1
    where m.rec<>'' and m.bout<>'' and (?=0 or m.rec<>'sw061b00')""",(int(sens),))
    db.execute("create index loc on chosen(date,tag,rec,bout,t,id)")
    db.execute("""create table numbered as
        select *,dense_rank() over(order by date,tag,rec,bout) g,
        row_number() over(partition by date,tag,rec,bout order by t,id) ord from chosen""")
    db.execute("create index loc2 on numbered(g,ord)")
    db.execute("""create table conflicts as select a.g,a.ord i,b.ord j from numbered a join numbered b on a.g=b.g and a.ord<b.ord
          where a.ok=1 and b.ok=1 and b.t-a.e<.05""")
    db.execute("create index c1 on conflicts(g,i,j)")
    db.execute("create index c2 on conflicts(g,j,i)")
    # Unlike prefix implementation, use only an anchor's ordinal cutoff and precomputed pair conflict table.
    # Candidate last-start rule uses SQL LEAD of immediately following raw row.
    sql="""with nextrow as (select *,lead(t) over w nt,lead(id) over w nid,lead(ok) over w nok,lead(f) over w nf
               from numbered window w as (partition by g order by ord)),
         anchors as (select * from nextrow where ok=1 and f=0 and nt>e and nt-e<=60 and nok=1
               and not exists (select 1 from conflicts c where c.g=nextrow.g and c.j=nextrow.ord)),
         history as (select a.id anchor,a.nid target,a.date,a.g,a.ord endpoint,a.t at,a.e ae,a.n clicks,
                (a.nf=1 and a.nt-a.e<=5) h,b.ord,b.t,b.e,b.f,b.ok,
                (b.ok=1 and not exists(select 1 from conflicts c where c.g=a.g and
                 ((c.i=b.ord and c.j<=a.ord) or c.j=b.ord))) clean
          from anchors a join numbered b on a.g=b.g and b.ord<=a.ord),
         lagged as (select *,lag(clean) over w pc,lag(e) over w pe from history window w as (partition by anchor order by ord)),
         runs as (select *,sum(case when clean=0 or pc is null or pc=0 or t-pe>60 then 1 else 0 end)
              over(partition by anchor order by ord rows unbounded preceding) rid from lagged),
         eligible as (select anchor,target,date,h,clicks,endpoint,max(rid) rid
              from runs group by anchor
              having sum(case when clean=1 and ord<endpoint and f=1 and e<=at-.05 then 1 else 0 end)>0)
         select a.anchor,a.target,a.date,a.h,a.clicks,
           exists(select 1 from runs r where r.anchor=a.anchor and r.ord=a.endpoint-1 and r.clean=1 and r.rid=a.rid and r.at-r.e>=5)
         from eligible a order by anchor"""
    result=list(db.execute(sql))
    # Full-file clean-run cases independently checked previously via recount.py; repeat exact parent match.
    r,_,_=M["load"](path,sens);cc,_=M["build"](r)
    full={k:{(r["anchor"],r["target_id"]) for r in cc[k]} for k in ("ending","initiation")}
    out=[]
    for a,b,d,h,clicks,opening in result:
        pair=(a,b);out.append((a,b,h,int(opening),int(pair in full["ending"]),int(pair in full["initiation"]),d))
    return out

def check(path,report):
    out={}
    for sens in (False,True):
        name="without_sw061b00" if sens else "primary"
        rr=sql_rows(path,sens)
        dig=hashlib.sha256(json.dumps(sorted(r[:6] for r in rr),separators=(",",":")).encode()).hexdigest()
        assert dig==report[name]["case_sha256"],(name,dig,report[name]["case_sha256"],len(rr))
        for sub in ("all","opening"):
            date=defaultdict(lambda:[0,0,0,0])
            for a,b,h,op,ka,ko,d in rr:
                if sub=="opening" and not op:continue
                date[d][h]+=1
                date[d][2+h]+=ko if sub=="opening" else ka
            assert dict(date)==report[name][sub]["date_counts"]
            pool=[sum(c[i] for c in date.values()) for i in range(4)]
            assert pool==report[name][sub]["pooled"]
            gaps=[c[3]/c[1]-c[2]/c[0] for c in date.values() if c[0] and c[1]]
            mean=sum(gaps)/len(gaps) if gaps else None
            if mean is not None:assert abs(mean-report[name][sub]["mean_retention_gap"])<1e-12
        out[name]={"opportunities":len(rr),"case_sha256":dig,"opening":sum(r[3] for r in rr),"all_counts":report[name]["all"]["pooled"]}
    print(json.dumps(out,sort_keys=True,indent=2))
if __name__=="__main__":check(sys.argv[1],json.load(open(sys.argv[2])))
