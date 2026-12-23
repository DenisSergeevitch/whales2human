"""Paired coda clocks. See skipped-plan.md for the decision, windows and limitations."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
import hashlib
from datetime import datetime
from itertools import accumulate
from pathlib import Path
import sys
from types import SimpleNamespace

import xlrd

S = 10**9
SOURCE = "dswp-2014-2016-retagged-maor-2025.csv"
HASH = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
RELEASE = {"061b":26830,"078a":35600,"085a":34260,"090b":32485,"106a":30655,
           "106b":32175,"114b":23390,"119a":33470,"119b":31620}


def verify(f, digest):
    if hashlib.sha256(f.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected version of {f.name}")


def save(path, rows):
    columns = dict.fromkeys(k for row in rows for k in row)
    with path.open("w") as f:
        writer = csv.DictWriter(f, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def read(d, m):
    calls, other, tags = defaultdict(list), defaultdict(list), defaultdict(set)
    marks = defaultdict(list)
    def add(src, tag, day, rec, uid, role, points, valid, name):
        gaps = [b-a for a,b in zip(points,points[1:])]
        limit = (RELEASE.get(tag,10**9)-30)*S
        timeline = (src, tag if src=="S19A" else rec)
        c = SimpleNamespace(t=points[0], end=points[-1], marks=points, gaps=gaps, uid=uid,
             day=day, tag=tag, rec=rec, name=name, role=role, src=src, key=timeline,
             ok=valid and 1<=len(gaps)<=40 and min(gaps)>0 and points[-1]<limit, dual=False)
        calls[(src,day,tag,rec)].append(c)
        marks[timeline].extend(points)
        tags[day].add(tag)
        if c.ok and role==1 and len(gaps)>=3:
            other[day,len(gaps)].append(c)
    verify(d/SOURCE,HASH)
    with (d/SOURCE).open(encoding="utf-8-sig") as f:
        for x in csv.DictReader(f):
            tag = x["Tag"][2:]
            day = datetime.strptime(x["Date"][-4:]+tag[:3],"%Y%j").date().isoformat()
            role = int(x["Whale"])
            n = int(x["nClicks"])
            start = round(float(x["TsTo"])*S)
            points = list(accumulate((round(float(x[f"ICI{k}"])*S) for k in range(1,min(n,41))),initial=start))
            ok = x["Focal"] in ("1.0","0.0") and (role==1)==(x["Focal"]=="1.0") and n<=41
            add("S19A",tag,day,x["REC"],int(x["codaNUM2018"]),role,points,ok,x["Name"])
    manifest = Path(__file__).with_name("inputs.sha256")
    for line in manifest.read_text().splitlines():
        digest, path = line.split()
        if not path.startswith("S04/"):
            continue
        file = m/Path(path).name
        verify(file,digest)
        tag = file.name[2:6]
        day = "2018-05-20" if tag[:3]=="140" else "2018-05-23"
        table = xlrd.open_workbook(str(file)).sheet_by_index(0)
        for j in range(1,table.nrows):
            n,r,_,_,*times = table.row_values(j)
            points = [round(round(t*60000)*S/60000) for t in times if t!=""]
            add("S04",tag,day,file.stem,j+1,{1:1,0:2,"":0}[r],points,
                r in (0,1) and n==len(points),"")
    for group in other.values():
        for x in group:
            x.dual = any(y.tag!=x.tag and max(abs(a-b) for a,b in zip(x.gaps,y.gaps))<=2_000_000
                         for y in group)
    for v in marks.values():
        v.sort()
    for (src,day,tag,rec), block in sorted(calls.items()):
        if src=="S19A" and tag!=min(tags[day]):
            continue
        for c in block:
            v = marks[c.key]
            c.collision = bisect_right(v,c.t+2_000_000)-bisect_left(v,c.t-2_000_000)>1
            c.good = c.ok and not c.dual and not c.collision
        yield sorted(block,key=lambda c:(c.t,c.uid))


def classify(r):
    if r<0.8:
        return "early"
    if r<=1.2:
        return "on"
    if r<1.65:
        return "late"
    return "skip" if r<=2.35 else "long"


def trial(block,i,n=3):
    curr = block[i]
    direction = "to_wearer" if curr.role==1 else "from_wearer"
    row = dict(source=curr.src,day=curr.day,tag=curr.tag,wearer=curr.name,rec=curr.rec,
               direction=direction,b=curr.uid,B=curr.t/S,br=curr.role)
    if curr.role==0:
        return row,"unassigned"
    previous = block[:i]
    b = [v for v in block[:i+1] if v.role==curr.role][-n:]
    partner = [v for v in previous if (v.role!=1 if curr.role==1 else v.role==1)]
    a = [v for v in partner if v.role==partner[-1].role][-n:]
    if min(len(a),len(b))<n:
        return row,"history"
    def clock(v):
        intervals = [y.t-x.t for x,y in zip(v,v[1:])]
        period = (v[-1].t-v[0].t)/(n-1)
        stable = min(intervals)>=S and max(intervals)<=8*S and max(intervals)-min(intervals)<=period/4
        return period,stable
    pa,oka = clock(a)
    pb,okb = clock(b)
    if not oka or not okb:
        return row,"irregular"
    due_a, due_b = a[-1].t+pa,curr.t+pb
    if not curr.t+.25*S<=due_a<=due_b-.25*S:
        return row,"phase"
    hist = a+b
    ids = lambda v: " ".join(str(x.uid) for x in v)
    strict = [v.uid for v in block[i+1-2*n:i+1]]==[v.uid for pair in zip(a,b) for v in pair]
    row.update(a=a[-1].uid,ar=a[-1].role,A=a[-1].t/S,ah=ids(a),bh=ids(b),
               pa=pa/S,pb=pb/S,dueA=due_a/S,dueB=due_b/S,lag=(due_b-due_a)/S,
               start_slot=(due_a-.2*pa)/S,end_slot=(due_a+.2*pa)/S,
               strict=int(strict),bad=int(any(not c.ok for c in hist)),dual=int(any(c.dual for c in hist)),
               collision=int(any(c.collision for c in hist)))
    # Forecast and assignment are fixed. Only evaluation and retrospective checks below.
    following = block[i+1:]
    x = next((v for v in following if v.role==a[-1].role),None)
    y = next((v for v in following if v.role==curr.role),None)
    row["end"] = block[-1].t/S
    row["astatus"] = "missing" if x is None else "good" if x.good else "contested"
    row["bstatus"] = "missing" if y is None else "good" if y.good else "contested"
    if x:
        ra = (x.t-a[-1].t)/pa
        row.update(na=x.uid,nextA=x.t/S,ra=ra,exposure=classify(ra),errorA=(x.t-due_a)/S)
    if y:
        rb = (y.t-curr.t)/pb
        row.update(nb=y.uid,nextB=y.t/S,rb=rb,response=classify(rb),errorB=(y.t-due_b)/S,
                   delay=max(-1,min(1,rb-1)))
    if x and y:
        z = pa if row["exposure"]=="skip" else x.t-due_a
        row.update(before=int(y.t<x.t),past=int(y.t>due_a+.2*pa),opportunity=int(due_b<x.t),
                   distinct=int(not any(c.role not in [curr.role,a[-1].role] for c in block
                       if min(a[0].t,b[0].t)<=c.t<=max(x.t,y.t))),
                   keep=abs(y.t-due_b)/S,adjust=abs(y.t-due_b-.5*z)/S,
                   wait=abs(y.t-due_b-z)/S,follow=abs((y.t-x.t)-(curr.t-a[-1].t))/S)
    if row["bad"]:
        return row,"invalid"
    if row["dual"]:
        return row,"disputed"
    if row["collision"]:
        return row,"collision"
    if not x or not y:
        return row,"incomplete"
    if not x.good or not y.good:
        return row,"contested"
    return row,"score"


def main(d,m,out,n=3):
    out.mkdir(exist_ok=True,parents=True)
    records = []
    for block in read(d,m):
        for i in range(len(block)):
            row,status = trial(block,i,n)
            records.append(dict(row,status=status))
    save(out/"ledger.csv",records)
    candidates = [r for r in records if "pa" in r]
    save(out/"forecast.csv",candidates)
    print("All",len(records),Counter(r["status"] for r in records))
    for src in ("S19A","S04"):
        for direction in ("to_wearer","from_wearer"):
            group = [r for r in candidates if r["source"]==src and r["direction"]==direction]
            score = [r for r in group if r["status"]=="score"]
            print(src,direction,len(group),Counter(r["status"] for r in group),Counter(r["exposure"] for r in score))
    for r in candidates:
        if r.get("exposure")=="skip":
            print(*(r.get(k,"-") for k in "rec direction ah bh na nb status".split()),
                  *(round(r.get(k,0),3) for k in "ra rb".split()))


if __name__=="__main__":
    main(*map(Path,sys.argv[1:4]))
