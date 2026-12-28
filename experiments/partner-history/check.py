"""Offline count model. Rebuild histories without outcome or pair features."""
from collections import Counter,defaultdict,namedtuple
from csv import DictReader
from hashlib import sha256
from math import isfinite, log2
from pathlib import Path
from statistics import mean
import sys
import numpy as np

Row=namedtuple("Row","line day tag scene role start end label")
Case=namedtuple("Case","row own other ids span")


def data(table,pairs):
    if sha256(table.read_bytes()).hexdigest()!="17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856":
        raise ValueError("S19A")
    if sha256(pairs.read_bytes().replace(b"\r\n",b"\n")).hexdigest()!="61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b":
        raise ValueError("T-3074")
    def rows(p):
        with p.open(encoding="utf-8-sig",newline="") as f:
            return list(DictReader(f))
    dates={}
    for r in rows(Path("tools/encounters.csv")):
        for v in r["views"].split():
            if v.startswith("S19A:"):
                dates["sw"+v[5:]]=r["date"]
    excluded={"2015-03-31"}
    for r in rows(pairs):
        if r["table"]=="S19A":
            excluded.update(dates[r[x]] for x in ["tag","other_tag"])
    raw=rows(table)
    events=[]
    for j,r in enumerate(raw,2):
        try:
            role=float(r["Whale"])
            s,d=float(r["TsTo"]),float(r["Duration"])
        except ValueError:
            continue
        tag=r["Tag"]
        scene=r["REC"]
        label=r["decision_tree_coda_type"].strip()
        if (not tag or not scene or not role.is_integer() or role<=0 or
            not isfinite(s+d) or d<0 or not label or label.lower()=="nan"):
            continue
        events.append(Row(j,dates[tag],tag,scene,int(role),s,s+d,label))
    print("raw valid dates alphabet",len(raw),len(events),len(set(dates.values())),len(set(r.label for r in events)))
    return events,excluded


def cases(events):
    groups=defaultdict(list)
    for e in events:
        groups[e.tag,e.scene].append(e)
    out=[]
    for y in events:
        past=defaultdict(list)
        for x in groups[y.tag,y.scene]:
            if x.end<y.start:
                past[x.role].append(x)
        for r,h in past.items():
            past[r]=sorted(h,key=lambda e:(e.end,e.start,e.line))[-10:]
        own=past.pop(y.role,[])
        rivals=[h for h in past.values() if len(h)==10]
        if not own or not rivals:
            continue
        other=max(rivals,key=lambda h:(h[-1].end,-h[0].role))
        ids={e.line for e in own+other+[y]}
        assert len(ids)==len(own)+11 and max(x.end for x in own+other)<y.start
        assert all(e.role!=y.role and e.tag==y.tag and e.scene==y.scene for e in other)
        out.append(Case(y,own,other,ids,other[-1].end-min(x.start for x in other)))
    return sorted(out,key=lambda r:r.row.line)


def gains(case,counts,vocab,control=None):
    y,own,other=case[:3]
    w=1 if y.start-own[-1].end<=5 else .25
    extra=w*(2+int(y.start-other[-1].end<=2))
    p=(4*(1+counts[y.label])/(vocab+counts.total())+sum(x.label==y.label for x in own)
       +extra*(own[-1].label==y.label))/(4+len(own)+extra)
    def gain(h):
        a=sum(x.label==y.label for x in h)/len(h)
        v=log2(.9+.1*a/p)
        assert abs(v-(log2(.9*p+.1*a)-log2(p)))<1e-12
        return v
    return [gain(other[-1:]),gain(other)]+([] if control is None else [gain(control)])


def evaluate(c,labels):
    if not c:
        print("no eligible cases")
        return
    days=sorted({e.row.day for e in c})
    print("eligible dates",len(c),len(days))
    folds=np.array_split(np.random.RandomState(42).permutation(len(c)),5)
    tables={}
    for name in ("window","purged","date"):
        splits=folds if name!="date" else [[k for k,e in enumerate(c) if e.row.day==day] for day in days]
        scored=defaultdict(list)
        seen,lost,empty=0,0,0
        for ix in splits:
            if not len(ix):
                continue
            held=[c[i] for i in ix]
            ix=set(ix)
            used=set.union(*(e.ids for e in held))
            train=[e for j,e in enumerate(c) if j not in ix]
            if name=="purged":
                size=len(train)
                train=[e for e in train if not e.ids & used]
                lost+=size-len(train)
            near=set().union(*(e.ids for e in train))
            seen+=sum(bool(e.ids & near) for e in held)
            if name!="window":
                assert near.isdisjoint(used)
            if not train:
                empty+=len(held)
                continue
            counts=Counter(t.row.label for t in train)
            for e in held:
                decoy=None
                if name=="date":
                    options=[t for t in train if t.row.tag!=e.row.tag and t.row.day!=e.row.day]
                    if options:
                        decoy=min(options,key=lambda t:(abs(e.span-t.span),t.row.line)).other
                scored[e.row.day].append(gains(e,counts,labels,decoy))
        print(name,"shared_test dropped_train_slots empty_test",seen,lost,empty)
        if not scored:
            continue
        a=[]
        for day, rows in sorted(scored.items()):
            avg=[mean(v) for v in zip(*rows)]
            print(day,len(rows),*(f"{x:+.5f}" for x in avg))
            a.append(avg)
        m=[mean(v) for v in zip(*a)]
        omit=[mean(t[1] for j,t in enumerate(a) if j!=i) for i in range(len(a))] if len(a)>1 else []
        print("equal",*(f"{v:+.6f}" for v in m),"positive",sum(t[1]>0 for t in a))
        if omit:
            print("ten omissions",f"{min(omit):+.6f}",f"{max(omit):+.6f}")
        if name=="date":
            print("gate",len(a)>=5 and not empty and len(m)==3 and m[1]>=.05 and
                  m[1]>max(m[0],m[2]) and sum(t[1]>0 for t in a)>=.7*len(a) and min(omit)>0)


if __name__=="__main__":
    events,excluded=data(*map(Path,sys.argv[1:]))
    n=len(set(e.label for e in events))
    for name,subset in [("all",events),("exclude linked dates",[e for e in events if e.day not in excluded])]:
        print(name,"valid",len(subset))
        panel=cases(subset)
        print("unsupported",len(subset)-len(panel))
        evaluate(panel,n)
