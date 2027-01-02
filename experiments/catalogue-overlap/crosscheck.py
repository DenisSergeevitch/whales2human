"""Direct integer join with a separate day graph and recount."""
from pathlib import Path
import csv
from fractions import Fraction
from datetime import datetime, timezone
from collections import defaultdict
import hashlib
import json

root=Path(__file__).resolve().parent
src=root.parent/"inputs"


def read(name):
    with (src/name).open(newline="",encoding="utf-8-sig") as file:
        c=csv.reader(file)
        next(c)
        return list(c)


def ticks(s):
    v=Fraction(s)*1000000
    assert v.denominator==1
    return int(v)


def day(t): return datetime.fromtimestamp(t,timezone.utc).date()


def components(items):
    sets=defaultdict(set)
    for k in items:
        for i in items[k][2]: sets[i].add(k)
    todo=set(items)
    comp={}
    while todo:
        key=todo.pop()
        block={key}
        queue=[key]
        while queue:
            for d in items[queue.pop()][2]:
                nxt=todo & sets[d]
                todo-=nxt
                block.update(nxt)
                queue.extend(nxt)
        label=min(d for k in block for d in items[k][2])
        for k in block:
            comp[k]=(label-day(0)).days
    return comp


def main():
    if not __debug__: raise RuntimeError("Enable assertions")
    for line in (root/"inputs.sha256").read_text().splitlines():
        sha,name=line.split()
        assert hashlib.sha256((src/name).read_bytes()).hexdigest()==sha
    items={}
    for panel in ("new","known"):
        for idx,c,dep,kind,t,holes,_ in read(panel+".csv"):
            file,at=c.split("@")
            span={day(float(t)+j) for j in [-4080,4320]}
            assert not holes and not ("s9" in dep and max(span)>=day(1585785600))
            items[panel,int(idx)]=((dep,file),ticks(at),span)
    assert len(items)==160
    whole=components(items)
    used={v for k,v in whole.items() if k[0]=="new"}
    sample={k:row for k,row in items.items() if k[0]=="new" or whole[k] not in used}
    dates=components(sample)
    files={(r[0],r[1]):(ticks(r[2]),r[5]) for r in read("recordings.csv") if r[0].startswith("dep")}
    assert len(files)==201
    keys={r[0] for r in sample.values() if r[0] in files}
    assert len(keys)==len({files[k][1] for k in keys})
    print("Gulf recordings",len(files),"distinct matched files",len(keys))
    raw=read("codas-gulf.csv")
    calls=[(r[0],(r[2],r[3]),ticks(r[4]),r[-1]=="clear") for r in raw]
    assert len(calls)==4999 and sum(z[3] for z in calls)==3381
    assert all(0<=ticks(r[4])<=files[r[2],r[3]][0]-ticks(r[7]) for r in raw)
    observed=json.loads((root/"witnesses.json").read_text())
    assert len(observed)==len(sample)==142
    checked=set()
    for r in observed:
        key=r["panel"],r["index"]
        checked.add(key)
        file,t,_=sample[key]
        assert dates[key]==r["group"] and file[0]==r["deployment"]
        assert (file in files)==r["file"]
        m=1000000
        assert r["full"]==(file in files and min(t,files[file][0]-t)>=1080*m)
        same=[(i,x-t,ok) for i,rec,x,ok in calls if rec==file]
        assert r["match"]==any(abs(x)<=5000 for _,x,_ in same)
        assert r["clear_match"]==any(ok and abs(x)<=5000 for _,x,ok in same)
        cand={i:x for i,x,ok in same if ok and m<abs(x)<=1080*m}
        assert sorted(cand)==r["ids"] and bool(cand)==r["witness"]
        assert (any(x<0 for x in cand.values()),any(x>0 for x in cand.values()))==(r["before"],r["after"])
        assert r["both"]==(r["before"] and r["after"])
        assert any(abs(x)>60*m for x in cand.values())==r["distant"]
        assert any(0<x<=30*m for x in cand.values())==r["near"]
        assert any(x>360*m for x in cand.values())==r["late"]
        assert any(m<abs(x)<=1080*m for _,x,_ in same)==r["inclusive"]
    assert checked==set(sample)
    for panel,counts in json.loads((root/"aggregate.json").read_text()).items():
        sub=[r for r in observed if panel=="combined" or panel==r["panel"]]
        for field in ("file","full","match","clear_match","before","after","both",
                      "witness","near","late","distant","inclusive"):
            assert counts[field]==len([r for r in sub if r[field]])
        assert sum(r["full"] and r["witness"] for r in sub)==counts["full_witness"]
        assert sum(r["clear_match"] and r["witness"] for r in sub)==counts["clear_match_witness"]
        assert len({r["group"] for r in sub if r["witness"]})==counts["date_hits"]
        for field in ("group","deployment"):
            labels={r[field] for r in sub}
            assert len(labels)==counts[field+"_count"]
            ratios=[]
            for l in labels:
                dropped=[r for r in sub if r[field]==l]
                ratios.append((counts["witness"]-sum(r["witness"] for r in dropped))/(len(sub)-len(dropped)))
            assert counts[field+"_drop"]==[min(ratios),max(ratios)]
        print(panel,len(sub),"verified")
    names={f[1] for f in files}
    print("First-panel exact filename hits ignoring recorder",sum(r[0][1] in names for k,r in sample.items() if k[0]=="new"))
    print("All checks passed.")


if __name__=="__main__":
    main()
