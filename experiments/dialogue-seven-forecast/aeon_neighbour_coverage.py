"""Independent parsing and structural ceiling, then two-center sensitivity."""
import csv, gzip, hashlib, json, math, re, sys, datetime as dt, sqlite3, statistics
from collections import Counter, defaultdict
from pathlib import Path
PREFIXES=("", "sides-", "last-", "inner-", "again-", "course-", "third-")
PAIRS=((30,60),(60,90),(90,120))
def inventory(root):
    root=Path(root); pins=json.loads(Path(__file__).with_name("aeon-neighbour-pins.json").read_text())
    for name,p in pins.items():
        raw=(root/name).read_bytes()
        assert (len(raw),hashlib.sha256(raw).hexdigest(),hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())==(p["bytes"],p["sha256"],p["blob"])
    bykey=defaultdict(set)
    for prefix in PREFIXES:
        track=defaultdict(list)
        with gzip.open(root/(prefix+"tracks.csv.gz"),"rt") as f:
            for r in csv.DictReader(f):
                if int(r["tilt"])==0:track[r["recording"],r["station_day"],int(r["whale"])].append((float(r["second"]),float(r["bearing"])))
        with open(root/(prefix+"pace.csv")) as f:
            for r in csv.DictReader(f):
                k=r["recording"],r["station_day"],int(r["whale"])
                bykey[k].add((tuple(sorted(r.items())),tuple(sorted(track[k]))))
    bad={k[0] for k,v in bykey.items() if len(v)>1}
    data={}
    for k,v in sorted(bykey.items()):
        if k[0] in bad:continue
        row,seq=next(iter(v));r=dict(row)
        if not seq or len(dict(seq))!=len(seq) or not all(math.isfinite(x) and math.isfinite(y) for x,y in seq):continue
        if (seq[0][0],seq[-1][0])!=(float(r["start"]),float(r["end"])) or abs(statistics.mean(b for _,b in seq)-float(r["bearing"]))>.06:continue
        m=re.search(r"(?<!\d)(\d{8})(?:T|_)",k[0])
        if not m:continue
        day=dt.datetime.strptime(m.group(1),"%Y%m%d").date()
        if dt.date(2023,12,17)<day<dt.date(2024,1,1):continue
        def log(v):
            try:
                x=float(v);return math.log(x) if .35<x<2 else None
            except ValueError:return None
        e,l=log(r["early"]),log(r["late"])
        if e is None:continue
        y,w,_=day.isocalendar()
        data[k]={"early":e,"late":l,"angles":{int(t):b for t,b in seq if t in (30,60,90,120)},
                 "date":day.isoformat(),"week":f"{y}-{w:02d}","split":"train" if day.year<2024 else "test","deployment":k[0].split(".")[0]}
    return data,bad
def ang(a,b):return abs((a-b+180)%360-180)
def assess(data):
    groups=defaultdict(list)
    for k in data:groups[k[:2]].append(k)
    stages=defaultdict(dict); primary={}; relaxed={}
    for k,a in data.items():
        others=[j for j in groups[k[:2]] if j!=k]
        if a["late"] is None or len(others)<2:continue
        stages["no_angle"][k]=len(others)
        for times in PAIRS:
            if not all(t in a["angles"] for t in times):continue
            opt=[j for j in others if all(t in data[j]["angles"] for t in times)]
            if len(opt)<2:continue
            stages["two_centers"][k]=len(opt)
            opt=[(statistics.median(ang(a["angles"][t],data[j]["angles"][t]) for t in times),j) for j in opt if all(ang(a["angles"][t],data[j]["angles"][t])>=12 for t in times)]
            if len(opt)<2:continue
            stages["focal_separated"][k]=len(opt)
            if any(ang(data[j]["angles"][t],data[h]["angles"][t])<12 for i,(_,j) in enumerate(opt) for _,h in opt[:i] for t in times):continue
            stages["mutually_separated"][k]=len(opt)
            opt.sort()
            if opt[1][0]-opt[0][0]<10:continue
            stages["margin"][k]=len(opt);relaxed[k]=(times,len(opt))
        times=(30,60,90,120)
        if not all(t in a["angles"] for t in times):continue
        opt=[(statistics.median(ang(a["angles"][t],data[j]["angles"][t]) for t in times),j)
             for j in others if all(t in data[j]["angles"] and ang(a["angles"][t],data[j]["angles"][t])>=12 for t in times)]
        opt.sort()
        if len(opt)>=2 and opt[1][0]-opt[0][0]>=10 and all(ang(data[j]["angles"][t],data[h]["angles"][t])>=12 for i,(_,j) in enumerate(opt) for _,h in opt[:i] for t in times):
            primary[k]=len(opt)
    stages["strict"]=primary
    def summary(d):
        o={}
        for s in ("train","test"):
            z=[k for k in d if data[k]["split"]==s]
            o[s]=dict(rows=len(z),recordings=len({k[0] for k in z}),dates=len({data[k]["date"] for k in z}),weeks=len({data[k]["week"] for k in z}),deployments=sorted({data[k]["deployment"] for k in z}),candidates=dict(sorted(Counter(d[k] for k in z).items())))
        return o
    out={s:summary(stages[s]) for s in ("no_angle","two_centers","focal_separated","mutually_separated","margin","strict")}
    return out,stages,relaxed

def sql_check(data,stages,relaxed):
    db=sqlite3.connect(":memory:");db.create_function("gap",2,ang)
    db.execute("create table track(i integer primary key,rec text,day text,late real, a30 real,a60 real,a90 real,a120 real)")
    keys=list(data)
    for i,k in enumerate(keys):
        a=data[k];db.execute("insert into track values(?,?,?,?,?,?,?,?)",(i,*k[:2],a["late"],*[a["angles"].get(t) for t in (30,60,90,120)]))
    db.execute("create index common on track(rec,day)")
    noangle={keys[i]:n for i,n in db.execute("select a.i,count(b.i) from track a join track b on a.rec=b.rec and a.day=b.day and a.i<>b.i where a.late is not null group by a.i having count(b.i)>=2")}
    assert noangle==stages["no_angle"]
    found=defaultdict(dict);result={}
    for times in (*PAIRS,(30,60,90,120)):
        cols=[f"a{t}" for t in times]
        allpresent=" and ".join(f"a.{c} is not null and b.{c} is not null" for c in cols)
        sep=" and ".join(f"gap(a.{c},b.{c})>=12" for c in cols)
        raw="select a.i,b.i,"+",".join(f"gap(a.{c},b.{c})" for c in cols)+" from track a join track b on a.rec=b.rec and a.day=b.day and a.i<>b.i where a.late is not null and "+allpresent
        k0=defaultdict(list);k1=defaultdict(list)
        for a,b,*g in db.execute(raw):
            k0[a].append(b)
            if min(g)>=12:k1[a].append((statistics.median(g),b))
        for a,opts in k0.items():
            if len(opts)>=2:found["two_centers"][keys[a]]=len(opts)
        for a,opts in k1.items():
            if len(opts)<2:continue
            found["focal_separated"][keys[a]]=len(opts)
            check=True
            for i,(_,b) in enumerate(opts):
                for _,c in opts[:i]:
                    if not db.execute("select 1 from track a,track b where a.i=? and b.i=? and "+sep,(b,c)).fetchone():check=False
            if not check:continue
            found["mutually_separated"][keys[a]]=len(opts);opts.sort()
            if opts[1][0]-opts[0][0]<10:continue
            found["margin"][keys[a]]=len(opts)
            result[keys[a]]=(times,len(opts))
        if len(times)==2 and times==PAIRS[-1]:
            for n in ("two_centers","focal_separated","mutually_separated","margin"):assert found[n]==stages[n],n
            assert result==relaxed
            result={}
    assert {k:n for k,(_,n) in result.items()}==stages["strict"]
    return dict(sql_checked_stages=6,sql_focal_keys=len(noangle),sql_strict_keys=len(result))
def main(root,first):
    data,bad=inventory(root);out,stages,relaxed=assess(data)
    first=json.load(open(first))
    assert json.loads(json.dumps(out["strict"]["train"]))==first["train"] and json.loads(json.dumps(out["strict"]["test"]))==first["test"]
    out.update(checked=sql_check(data,stages,relaxed),quarantined=len(bad),scores=0)
    print(json.dumps(out,indent=2,sort_keys=True))
if __name__=="__main__":main(*sys.argv[1:])
