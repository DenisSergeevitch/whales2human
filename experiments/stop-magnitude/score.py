"""Directional loss of detections over five seconds. See plan.md. No network."""
import csv
import gzip
import hashlib
import json
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path

import duckdb
import numpy as np

HERE = Path(__file__).resolve().parent
MA = HERE.parent / "whale-minutes"
CODES = ["2022", "2023", "2024", "BLE2018-384", "BLE2019-705"]
SECTORS = np.arange(30)
FAR = abs((SECTORS[:,None] - SECTORS + 15) % 30 - 15) >= 4
HEADER = "code recording k A B earlier later drop control before prior late wideA wideB wideControl zero zeroControl distance".split()


def verify(folder):
    pins = (HERE / "inputs.sha256").read_text().splitlines()
    assert len(pins) == 11
    for line in pins:
        sha, name = line.split()
        with ((folder if name.endswith(".parquet") else MA)/name).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != sha:
                raise ValueError(f"Check input {name}")


def grid(t, sector, n):
    """Count in 5 s bins, mark active ends and count regular triples in the past 15 s."""
    idx = np.lexsort((t, sector))
    t, s = t[idx], sector[idx]
    k = (t//5).astype(int)
    cell = k*30+s
    counts = np.bincount(cell, minlength=30*n).reshape(n,30)
    ends = np.bincount(cell[t-5*k >= 3], minlength=30*n).reshape(n,30) > 0
    active = (counts>=3) & ends
    gaps = np.diff(t)
    p,q = gaps[:-1], gaps[1:]
    ok = ((s[2:]==s[:-2]) & (p>.35) & (q>.35) & (p<1.6) & (q<1.6) &
          (abs(p-q)<.2*q))
    # Each valid triple starting in bin a and ending in b qualifies at b+1,...,a+3.
    start = (k[2:][ok]+1)*30 + s[2:][ok]
    end = (k[:-2][ok]+4)*30 + s[2:][ok]
    delta = (np.bincount(start,minlength=30*n)[:30*n] -
             np.bincount(end,minlength=30*n)[:30*n]).reshape(n,30)
    ready = np.cumsum(delta,axis=0)>=4
    ready[:4] = False
    ready[3:] &= (active[2:-1] & (counts[1:-2]>=3) & (counts[:-3]>=3))
    return counts, active, ready


def match(c, on, ready, k, a, b, step):
    choices = []
    for d in range(6,37):
        z = k+step*d
        if z<4 or z>=len(c)-1:
            break
        if not (ready[z,a] and on[z,a] and ready[z,b] and on[z,b]):
            continue
        if abs(c[k,b]-c[z,b])>2:
            continue
        cost = sum(abs(c[k-j,b]-c[z-j,b]) for j in range(4))
        cost += sum(abs(c[k-j,a]-c[z-j,a]) for j in range(1,4))
        choices.append((int(cost),d,z))
    return min(choices,default=(None,None,None))


def choose(c, on, ready, k, a):
    peers = SECTORS[ready[k] & on[k] & FAR[a]]
    if not len(peers):
        return None,None,None
    b = int(peers[np.argmax(c[k-3:k+1,peers].sum(axis=0))])
    cost,_,z = match(c,on,ready,k,a,b,-1)
    return b,z,cost


def events(code, rec, t, s, n, counts, guard, levels):
    c, on, r = grid(t,s,n)
    eligible = r & (c==0)
    counts["regular_histories"] += int(r[:-1].sum())
    counts["quiet_A"] += int(eligible[:-1].sum())
    for k,a in zip(*np.nonzero(eligible[:-1])):
        k,a = int(k),int(a)
        b,z,cost = choose(c,on,r,k,a)
        if b is None:
            counts["no_B"] += 1
            continue
        if guard:
            # Remove every detection at or beyond the decision time. Keep known duration.
            use = t < 5*(k+1)
            cc,oo,rr = grid(t[use],s[use],n)
            assert rr[k,a] and cc[k,a]==0 and choose(cc,oo,rr,k,a)==(b,z,cost)
        y = int(c[k+1,b]<2)
        if z is None:
            counts["no_control"] += 1
            counts["unmatched_breaks"] += y
            yield [code,rec,k,a,b,None,None,y]+[None]*10
            continue
        counts["matched"] += 1
        _,_,l = match(c,on,r,k,a,b,1)
        def wide(j,v):
            return sum(c[j,(v+x)%30] for x in (-1,0,1))
        yield [code,rec,k,a,b,z,l,y,int(c[z+1,b]<2),int(c[k-4,b]<2),
               int(c[z-4,b]<2),None if l is None else int(c[l+1,b]<2),
               int(wide(k,a)==0),int(wide(k+1,b)<2),int(wide(z+1,b)<2),
               int(c[k+1,b]==0),int(c[z+1,b]==0),cost]


def extract(folder,code,days,emit=events):
    meta = {}
    screened = Counter()
    with gzip.open(MA/"recordings"/(code+".csv.gz"),"rt") as f:
        for r in csv.DictReader(f):
            rec=r["recording"]
            screened["files"]+=1
            if (code,rec[:8]) not in days:
                screened["day_out"]+=1
            elif float(r["fit"] or -1)<70:
                screened["fit_out"]+=1
            else:
                meta[rec] = (int(r["seconds"])//5,int(r["clicks"]))
    screened["eligible_files"]=len(meta)
    screened["eligible_dates"]=len({r[:8] for r in meta})
    screened["input_clicks"]=sum(pair[1] for pair in meta.values())
    sql = """select recording, second::double as t,
             round(bearing::double*10)::integer as angle, echo,
             round(loud::double*10)::integer as level10
             from read_parquet(?)
             where round(loud::double*10)>=120 and round(khz::double*100)<460
               and abs(round(height::double*10))<=300 order by recording,second"""
    data=duckdb.execute(sql,[str(folder/(code+".parquet"))]).fetchnumpy()
    stamps,starts=np.unique(data["recording"],return_index=True)
    total=len(data["t"])
    variants = {lab:(Counter(),[]) for lab in ("main","no_echo","rotate")}
    for rec,x,y in zip(stamps,starts,[*starts[1:],total]):
        if rec not in meta:
            continue
        n=meta[rec][0]
        u=data["t"][x:y]
        live=(u>=0)&(u<n*5)
        t=u[live]
        az=data["angle"][x:y][live]
        echo=data["echo"][x:y][live]
        level=data["level10"][x:y][live]
        screened["retained"]+=len(t)
        if len(t)<9:
            continue
        for lab,(count,rows) in variants.items():
            ang=(az-(60 if lab=="rotate" else 0))%3600//120
            v,sector=(t[~echo],ang[~echo]) if lab=="no_echo" else (t,ang)
            if len(v)<9:
                continue
            levels=level[~echo] if lab=="no_echo" else level
            rows.extend(emit(code,rec,v,sector,n,count,lab=="main",levels))
    return screened,variants


def week(day):
    d=datetime.strptime(day,"%Y%m%d")
    return (d-timedelta(days=d.weekday())).strftime("%Y%m%d")


def summary(rows, outcome="drop", control="control", detail=False):
    if not rows:
        return {"n":0}
    d=np.array([[r[outcome],r[control],r["before"],r["prior"]] for r in rows],int)
    diff=d[:,0]-d[:,1]
    result=dict(n=len(d),after=int(d[:,0].sum()),control=int(d[:,1].sum()),
                only_after=int((diff>0).sum()),only_control=int((diff<0).sum()),
                both=int((d[:,0]*d[:,1]).sum()),neither=int(((d[:,0]+d[:,1])==0).sum()),
                pp=round(100*float(diff.mean()),6))
    days=np.array([r["recording"][:8] for r in rows])
    blocks=np.array([week(k) for k in days])
    result.update(files=len({(r["code"],r["recording"]) for r in rows}),
                  days=len(set(days)),weeks=len(set(blocks)))
    contrasts=np.column_stack([diff,d[:,2]-d[:,3],diff-d[:,2]+d[:,3]])
    weeks,ix=np.unique(blocks,return_inverse=True)
    sums=np.column_stack([np.bincount(ix),*(np.bincount(ix,weights=col) for col in contrasts.T)])
    draws=np.random.default_rng(2069).integers(len(weeks),size=(10000,len(weeks)))
    sampled=sums[draws].sum(1)
    limits=np.percentile(100*sampled[:,1:]/sampled[:,:1],[2.5,97.5],axis=0).T.round(6)
    result["ci"]=limits[0].tolist()
    if detail:
        result.update(before=int(d[:,2].sum()),prior=int(d[:,3].sum()),
                      placebo_pp=round(100*float(contrasts[:,1].mean()),6),
                      placebo_ci=limits[1].tolist(),
                      adjusted_pp=round(100*float(contrasts[:,2].mean()),6),
                      adjusted_ci=limits[2].tolist())
        result["equal_date_pp"]=round(100*float(np.mean([diff[days==day].mean()
                                                         for day in sorted(set(days))])),6)
        for tag, labels in (("day",days),("week",blocks)):
            if len(set(labels))>1:
                leave=[(round(100*float(diff[labels!=k].mean()),6),str(k)) for k in sorted(set(labels))]
                result["omit_"+tag]=[min(leave),max(leave)]
                busy=sorted(Counter(labels).items(),key=lambda x:(-x[1],x[0]))[0]
                result["busy_"+tag]=[str(busy[0]),busy[1],
                                     round(100*float(diff[labels!=busy[0]].mean()),6)]
    return result


def main(folder,out):
    if not __debug__:
        raise RuntimeError("Enable assertions")
    verify(folder)
    out.mkdir(exist_ok=True,parents=True)
    with (MA/"days.csv").open() as f:
        days={(r["recorder"],r["day"]) for r in csv.DictReader(f) if r["kind"]=="sperm"}
    report,allrows={},defaultdict(list)
    for code in CODES:
        screens,variants=extract(folder,code,days)
        report[code]={"inventory":dict(screens)}
        for name,(counts,rows) in variants.items():
            report[code][name]=dict(counts)
            allrows[name].extend(dict(zip(HEADER,r,strict=True)) for r in rows)
        print(code,dict(screens),dict(variants["main"][0]),flush=True)
    for label,rows in allrows.items():
        with (out/(label+".csv")).open("w",newline="") as f:
            w=csv.DictWriter(f,fieldnames=HEADER,lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
        report[label]=summary([r for r in rows if r["earlier"] is not None],detail=label=="main")
    ok=[r for r in allrows["main"] if r["earlier"] is not None]
    for code in CODES:
        report[code]["result"]=summary([r for r in ok if r["code"]==code])
    for name in ("BLE","NEC"):
        report[name]=summary([r for r in ok if r["code"].startswith("BLE")==(name=="BLE")])
    earlier=[(r["code"],r["recording"],r["earlier"],r["A"],r["B"]) for r in ok]
    report["distinct_controls"]=len(set(earlier))
    report["distinct_B_outcomes"]=len({(r["code"],r["recording"],r["k"],r["B"]) for r in ok})
    first={}
    for r in ok:
        first.setdefault((r["code"],r["recording"]),r)
    report["first"]=summary(list(first.values()))
    report["zero"]=summary(ok,"zero","zeroControl")
    wide=[r for r in ok if r["wideA"]]
    report["wide"]=summary(wide,"wideB","wideControl")
    report["wide_same_sample"]=summary(wide)
    later=[r for r in ok if r["later"] is not None]
    report["early_common"]=summary(later)
    report["late_common"]=summary(later,"drop","late")
    with (out/"dates.csv").open("w",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(["date","n","after","control","before","prior"])
        for d in sorted({r["recording"][:8] for r in ok}):
            day=[r for r in ok if r["recording"][:8]==d]
            w.writerow([d,len(day),*(sum(r[k] for r in day) for k in ("drop","control","before","prior"))])
    (out/"summary.json").write_bytes((json.dumps(report,indent=2,sort_keys=True)+"\n").encode())
    for k,v in report.items():
        if k not in CODES:
            print(k,v)


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
