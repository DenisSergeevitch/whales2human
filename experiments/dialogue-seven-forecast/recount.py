"""Independent SQLite interval/adjacency recount and direct augmented least squares.
Uses the primary feature arrays only after independently matching all endpoint IDs.
"""
import csv, datetime, hashlib, json, math, sqlite3, sys, runpy
from collections import defaultdict, Counter
from pathlib import Path
import numpy as np
M=runpy.run_path(str(Path(__file__).with_name("cases.py")))
NAMES=M["TASKS"]
def reconstruct(path,sensitivity=False):
    db=sqlite3.connect(":memory:")
    db.execute("create table marks(id integer,date text,tag text,rec text,bout text,t real,e real,f integer,role integer,valid integer)")
    with open(path,newline="") as f:
        for i,r in enumerate(csv.DictReader(f)):
            date=(datetime.date(int(r["Date"][-4:]),1,1)+datetime.timedelta(days=int(r["Tag"][2:5])-1)).isoformat()
            t=float(r["TsTo"]);e=None;foc=None;role=None;ok=0
            try:
                count=int(r["nClicks"]);foc=int(float(r["Focal"]));role=int(r["Whale"])
                gaps=[float(r["ICI%d"%j]) for j in range(1,count)]
                duration=sum(gaps);given=float(r["Duration"])
                ok=int(2<=count<=41 and all(math.isfinite(g) and g>0 for g in gaps)
                    and math.isfinite(t) and math.isfinite(given) and given>0
                    and abs(given-duration)<=.01 and foc in [0,1] and ((role==1)==(foc==1))
                    and r["guy_coda_type"] in M["TYPES"])
                e=t+duration if ok else None
            except (ValueError,KeyError,OverflowError):pass
            db.execute("insert into marks values (?,?,?,?,?,?,?,?,?,?)",(i,date,r["Tag"],r["REC"],r["Bout"],t,e,foc,role,ok))
    # View selection is SQL rank, not primary defaultdict code. Check all interval pairs before adjacency.
    sql="""
    with tagcounts as (select date,tag,count(*) n from marks where tag not in ('sw106a','sw133b') group by date,tag),
    chosen as (select date,tag,row_number() over(partition by date order by n desc,tag) rank from tagcounts),
    selected as (select m.* from marks m join chosen c on m.date=c.date and m.tag=c.tag and c.rank=1 where m.rec<>'' and m.bout<>'' and (?=0 or m.rec<>'sw061b00')),
    clean as (select a.*, (valid=1 and not exists (
          select 1 from selected b where b.date=a.date and b.tag=a.tag and b.rec=a.rec and b.bout=a.bout and b.id<>a.id and b.valid=1 and
          (( (a.t<b.t or (a.t=b.t and a.id<b.id)) and b.t-a.e<.05 )
            or ((b.t<a.t or (b.t=a.t and b.id<a.id)) and a.t-b.e<.05))
         )) ok from selected a),
    adjacent as (select *,lag(ok) over w prevok,lag(e) over w preve from clean
          window w as (partition by date,tag,rec,bout order by t,id)),
    runs as (select *,sum(case when ok=0 or prevok is null or prevok=0 or t-preve>60 then 1 else 0 end)
          over(partition by date,tag,rec,bout order by t,id rows unbounded preceding) rid from adjacent)
    select date,tag,rec,bout,rid,id,t,e,f,role from runs where ok=1 order by date,tag,rec,bout,rid,t,id
    """
    data=defaultdict(list);hist=defaultdict(list);oldpairs=defaultdict(list)
    for *g,id,t,e,f,role in db.execute(sql,(int(sensitivity),)):
        data[tuple(g)].append((id,t,e,f,role))
    found={k:[] for k in NAMES}
    def add(k,a,b):found[k].append((a[0],b[0]))
    for key,run in data.items():
        g=key[:-1]
        for i,(a,b) in enumerate(zip(run,run[1:])):
            prev=[p for p in hist[g] if p[2]<=a[1]-.05]+run[:i]
            if not any(p[3]==1 for p in prev):continue
            gap=b[1]-a[2]
            if a[3]==0:
                add("ending",a,b)
                if i and a[1]-run[i-1][2]>=5:add("initiation",a,b)
                if gap<=10:
                    add("turn",a,b)
                    if b[3]==1:
                        add("timing",a,b);add("content",a,b)
                        candidates=[(u,v) for u,v in oldpairs[g] if v[2]<=a[1]-.05]
                        for u,v in zip(run[:i],run[1:i]):
                            if u[3]==0 and v[3]==1 and v[1]-u[2]<=10:candidates.append((u,v))
                        roles={u[4] for u,v in candidates}
                        if a[4] in roles and len(roles)>1 and g[2]!="sw061b00":add("adaptation",a,b)
            else:
                later=next((v for v in run[i+1:] if v[3]==1),None)
                cutoff=a[2]+3
                if later is not None and cutoff+.05<=later[1]<=a[2]+30 and not any(
                    v[1]<cutoff+.05 and v[2]>cutoff-.05 for v in run[i+1:]):
                    add("repair",a,later)
        hist[g]+=run
        oldpairs[g]+=[(u,v) for u,v in zip(run,run[1:]) if u[3]==0 and v[3]==1 and v[1]-u[2]<=10]
    return found

def direct_fit(A,Y,dates):
    out=[]
    for date in sorted(set(dates)):
        train=dates!=date;test=~train
        freq=Counter(dates[train]);w=np.array([1/freq[d] for d in dates[train]]);w/=sum(w)
        center=np.average(A[train],axis=0,weights=w)
        scale=np.sqrt(np.average((A[train]-center)**2,axis=0,weights=w));scale[scale<1e-12]=1
        x=np.column_stack((np.ones(sum(train)),(A[train]-center)/scale))
        ridge=np.column_stack((np.zeros(A.shape[1]),np.eye(A.shape[1])*np.sqrt(.1)))
        d=np.vstack((x*np.sqrt(w[:,None]),ridge))
        yy=np.vstack((Y[train]*np.sqrt(w[:,None]),np.zeros((A.shape[1],Y.shape[1]))))
        beta=np.linalg.lstsq(d,yy,rcond=None)[0]
        p=np.clip(np.column_stack((np.ones(sum(test)),(A[test]-center)/scale))@beta,0,1)
        s=p.sum(1,keepdims=True);p=np.divide(p,s,out=np.full_like(p,1/Y.shape[1]),where=s>0)
        out.append([str(date),float(np.mean(np.sum((p-Y[test])**2,axis=1)))])
    return out

def run(path):
    all_out={}
    for sens in (False,True):
        found=reconstruct(path,sens)
        runs,_,_=M["load"](path,sens);rows,_=M["build"](runs)
        result={}
        for task in NAMES:
            rr=rows[task];a=sorted(found[task]);b=sorted((r["anchor"],r["target_id"]) for r in rr)
            assert a==b,(task,len(a),len(b),list(set(a)^set(b))[:10])
            dates=np.asarray([r["date"] for r in rr])
            result[task]={"cases":len(a),"dates":len(set(dates)),"case_sha256":hashlib.sha256(json.dumps(a,separators=(",",":")).encode()).hexdigest()}
            if len(a)<20 or len(set(dates))<6 or len(a)-max(Counter(dates).values())<20:continue
            x=np.asarray([r["base"] for r in rr]);z=np.asarray([r["extra"] for r in rr])
            k=len(M["TYPES"]) if task in ("content","adaptation") else 2
            y=np.eye(k)[[r["y"] for r in rr]]
            result[task]["baseline"]=direct_fit(x,y,dates)
            result[task]["added"]=direct_fit(np.column_stack((x,z)),y,dates)
        all_out["sensitivity" if sens else "primary"]=result
    print(json.dumps(all_out,sort_keys=True,indent=2))
if __name__=="__main__":run(sys.argv[1])
