"""Join the two published catalogues without reading any animal outcome."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
from decimal import Decimal as D
from pathlib import Path
from statistics import mean
import csv
import hashlib
import json

root=Path(__file__).resolve().parent
data=root.parent/"inputs"


def read(name):
    with (data/name).open(encoding="utf-8-sig",newline="") as s:
        return list(csv.DictReader(s))


def group(rows):
    parts=[]
    for r in rows:
        day=r["days"].copy()
        members=[r]
        for dates,block in parts[:]:
            if day.intersection(dates):
                day.update(dates)
                members+=block
                parts.remove((dates,block))
        parts.append((day,members))
    return parts


def selection():
    rows=[]
    for name in ("new","known"):
        records=read(name+".csv")
        assert len(records)==(73 if name=="new" else 87)
        for row in records:
            assert not row["holes"].strip()
            t=D(row["clock"])
            assert "s9" not in row["deployment"] or t+4320<1585785600
            days=set(range(int((t-4080)//86400),int((t+4320)//86400)+1))
            rows.append(dict(panel=name,days=days,r=row))
    keep=[]
    for dates,members in group(rows):
        if any(m["panel"]=="new" for m in members):
            keep.extend(m for m in members if m["panel"]=="new")
        else:
            keep.extend(members)
    for days,members in group(keep):
        assert len({m["panel"] for m in members})==1
        for m in members: m["group"]=min(days)
    return keep


def count(rows):
    cols="file full match clear_match before after both witness near late distant inclusive".split()
    out={k:sum(r[k] for r in rows) for k in cols}
    out["n"]=len(rows)
    for k in ("full","clear_match"):
        out[k+"_witness"]=sum(r["witness"] and r[k] for r in rows)
    out["date_hits"]=len({r["group"] for r in rows if r["witness"]})
    for k in ("group","deployment"):
        ids={r[k] for r in rows}
        out[k+"_count"]=len(ids)
        fractions=[mean(r["witness"] for r in rows if r[k]!=v) for v in ids]
        out[k+"_drop"]=[min(fractions),max(fractions)]
    return out


def main():
    if not __debug__: raise RuntimeError("Enable assertions")
    for line in (root/"inputs.sha256").read_text().splitlines():
        digest,name=line.split()
        assert hashlib.sha256((data/name).read_bytes()).hexdigest()==digest
    assert "gulf-s9-is-s7" in (data/"known-faults.csv").read_text()
    files={(r["deployment"],r["recording"]):r for r in read("recordings.csv")}
    assert len(files)==443
    assert sum(dep.startswith("dep") for dep,rec in files)==201
    calls=read("codas-gulf.csv")
    assert len(calls)==len({r["coda"] for r in calls})==4999
    assert sum(r["grade"]=="clear" for r in calls)==3381
    assert {r["grade"] for r in calls}=={"clear","likely"}
    known=defaultdict(list)
    for r in calls:
        key=r["recorder"],r["recording"]
        t=D(r["start_s"])
        assert 0<=t<t+D(r["Duration"])<=D(files[key]["seconds"])
        known[key].append((t,r["grade"],r["coda"]))
    for v in known.values(): v.sort()
    rows=[]
    used=set()
    for block in selection():
        r=block["r"]
        rec,sec=r["call"].split("@")
        key=r["deployment"],rec
        t=D(sec)
        found=key in files
        if found:
            used.add(key)
            assert 0<t<D(files[key]["seconds"])
        full=found and t>=1080 and t+1080<=D(files[key]["seconds"])
        c=known.get(key,[])
        x=bisect_left(c,(t-1080,))
        y=bisect_right(c,(t+1080,"~"))
        w=[(a-t,b,i) for a,b,i in c[x:y]]
        matched=[g for d,g,_ in w if abs(d)<=D("0.005")]
        other=[(d,i) for d,g,i in w if abs(d)>1 and g=="clear"]
        left=any(d<0 for d,_ in other)
        right=any(d>0 for d,_ in other)
        rows.append(dict(panel=block["panel"],index=int(r["encounter"]),group=block["group"],
                         deployment=key[0],file=found,full=full,match=bool(matched),
                         clear_match="clear" in matched,before=left,after=right,both=left and right,
                         witness=bool(other),near=any(1<d<=30 for d,_ in other),
                         late=any(360<d<=1080 for d,_ in other),
                         distant=any(abs(d)>60 for d,_ in other),
                         inclusive=any(abs(d)>1 for d,_,_ in w),
                         ids=sorted(i for _,i in other)))
    assert len({files[k]["sha256"] for k in used})==len(used)
    res={}
    for panel,n,g in (("new",73,59),("known",69,57),("combined",142,116)):
        sub=[r for r in rows if panel=="combined" or r["panel"]==panel]
        a=count(sub)
        assert a["n"]==n and a["group_count"]==g
        res[panel]=a
        print(panel,a)
    (root/"aggregate.json").write_text(json.dumps(res,indent=2)+"\n")
    (root/"witnesses.json").write_text(json.dumps(rows,indent=1)+"\n")


if __name__=="__main__":
    main()
