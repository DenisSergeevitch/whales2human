"""Independent SQL opening universe, augmented ridge and exact bound residuals."""
import csv,datetime,hashlib,json,math,sqlite3,sys
from collections import Counter,defaultdict
from pathlib import Path
import runpy
import numpy as np
M=runpy.run_path(str(Path(__file__).with_name("cases.py")))
def sql_anchors(path):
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
    where m.rec<>'' and m.bout<>'' and (?=0 or m.rec<>'sw061b00')""",(0,))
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
         anchors as (select * from nextrow where ok=1 and f=0 and (nt is null or nt>e)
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
    return sorted(a for a,b,d,h,clicks,opening in result if opening)
def independently_fit(train,rows,added):
    # Share only frozen feature construction; solve the augmented penalized LS design,
    # not the primary dual prediction operator.
    keys=lambda r:r["base"]+r["extra"] if added else r["base"]
    x=np.asarray([keys(r) for r in train]);q=np.asarray([keys(r) for r in rows])
    y=np.eye(2)[[r["y"] for r in train]]
    ds=np.array([r["date"] for r in train]);ts=np.array([r["date"] for r in rows]);p=np.zeros(len(rows))
    for d in sorted(set(ts)):
        tr=ds!=d;te=ts==d
        freq=Counter(ds[tr]);w=np.array([1/freq[a] for a in ds[tr]]);w/=sum(w)
        mu=np.average(x[tr],axis=0,weights=w);sd=np.sqrt(np.average((x[tr]-mu)**2,axis=0,weights=w))
        sd[sd<1e-12]=1
        design=np.column_stack([np.ones(sum(tr)),(x[tr]-mu)/sd])
        ridge=np.column_stack([np.zeros(x.shape[1]),np.sqrt(.1)*np.eye(x.shape[1])])
        xaug=np.vstack([design*np.sqrt(w[:,None]),ridge])
        yaug=np.vstack([y[tr]*np.sqrt(w[:,None]),np.zeros((x.shape[1],2))])
        coeff=np.linalg.lstsq(xaug,yaug,rcond=None)[0]
        z=np.clip(np.column_stack([np.ones(sum(te)),(q[te]-mu)/sd])@coeff,0,1)
        den=z.sum(1,keepdims=True);z=np.divide(z,den,out=np.full_like(z,.5),where=den>0)
        p[te]=z[:,1]
    return p

def analytic(rows,stats,recorded_fixed):
    dates=Counter(r["date"] for r in rows);intervals=[];base=[];added=[]
    for r in rows:
        w=1/(len(dates)*dates[r["date"]])
        vals=[r["y"]] if r["status"]=="retained" or (recorded_fixed and r["y"] is not None) else [0,1]
        b=[2*w*(r["p0"]-h)**2 for h in vals]
        a=[2*w*(r["p1"]-h)**2 for h in vals]
        base.append(b);added.append(a);intervals.append([u-v for u,v in zip(b,a)])
    for pairs,key in [(base,"baseline_range"),(added,"added_range"),(intervals,"gain_range")]:
        expected=[sum(min(z) for z in pairs),sum(max(z) for z in pairs)]
        assert np.max(np.abs(np.asarray(expected)-stats[key]))<1e-9,(key,expected,stats[key])
    low,high=stats["relative_range"]
    lo=sum(min(g-low*b for g,b in zip(gg,bb)) for gg,bb in zip(intervals,base))
    hi=sum(max(g-high*b for g,b in zip(gg,bb)) for gg,bb in zip(intervals,base))
    assert max(abs(lo),abs(hi))<1e-9,(lo,hi)
    # Directly score the reported extremizer, using published anchor locators and independent probabilities.
    for key,r in stats["extrema"].items():
        lookup=dict(r["unknown_h"]);v0=v1=0.
        for x in rows:
            y=lookup.get(x["anchor"],x["y"]);assert y is not None
            w=1/(len(dates)*dates[x["date"]])
            v0+=2*w*(x["p0"]-y)**2;v1+=2*w*(x["p1"]-y)**2
        assert max(abs(v0-r["baseline"]),abs(v1-r["added"]),abs(v0-v1-r["gain"]))<1e-9
    return {"absolute_gain_analytic":stats["gain_range"],"fractional_residual_at_extrema":[lo,hi]}

def check(path,report):
    source=runpy.run_path(str(Path(__file__).with_name("opener_bounds.py")))
    train,rows=source["collect"](path)
    ids=sql_anchors(path);assert ids==[r["anchor"] for r in rows]
    assert ids==[r["anchor"] for r in report["case_predictions"]]
    p0=independently_fit(train,rows,False);p1=independently_fit(train,rows,True)
    maxdiff=max(max(abs(x-r["p0"]),abs(z-r["p1"])) for x,z,r in zip(p0,p1,report["case_predictions"]))
    assert maxdiff<1e-9,maxdiff
    for r,x,z in zip(rows,p0,p1):r.update(p0=float(x),p1=float(z))
    out={"opener_ids_sha256":hashlib.sha256(json.dumps(ids,separators=(",",":")).encode()).hexdigest(),
         "n":len(rows),"independent_prediction_max_abs_difference":maxdiff}
    for key in ("primary","recorded_fixed","without_largest","without_largest_recorded_fixed"):
        r=[x for x in rows if not key.startswith("without_largest") or x["date"]!=report["largest_date"]]
        out[key]=analytic(r,report[key],key.endswith("recorded_fixed"))
    print(json.dumps(out,sort_keys=True,indent=2))
if __name__=="__main__":check(sys.argv[1],json.load(open(sys.argv[2])))
