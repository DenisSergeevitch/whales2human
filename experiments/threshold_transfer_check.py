"""T-947. Separate decimal reconstruction, threshold ranks, original-unit QR and replacements."""

import sys
from collections import Counter, defaultdict
import csv
from datetime import date, timedelta
from decimal import Decimal
from hashlib import sha256
from itertools import pairwise
from math import log
from pathlib import Path
from statistics import fmean, pstdev

import numpy as np
import xlrd


def records(table, root, manifest):
    digest = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    if sha256(table.read_bytes()).hexdigest() != digest:
        raise ValueError("Expected the pinned S19A data")
    dates = defaultdict(list)
    with table.open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            year = int(r["Date"][-4:])
            day = date(year, 1, 1) + timedelta(days=int(r["Tag"][2:5])-1)
            name = int(r["IDN"])
            focal = (r["Focal"], r["Whale"]) == ("1.0", "1") and name > 0
            other = (r["Focal"], r["Whale"], name) == ("0.0", "2", 0)
            n = int(r["nClicks"])
            gaps = []
            if 3 <= n <= 41:
                gaps = [round(Decimal(r[f"ICI{j}"] or "0")*10**7) for j in range(1, n)]
                if any(t <= 0 for t in gaps):
                    gaps = []
            dates[day].append(dict(tag=r["Tag"], rec=r["REC"], row=i, first=round(Decimal(r["TsTo"])*10**7),
                                   g=gaps, wearer=focal, other=other, animal=name))
    sheets = 0
    for pair in manifest.read_text().splitlines():
        hashval, filename = pair.split()
        if filename.startswith("S04/") and filename.endswith(".xls"):
            path = root / filename
            if sha256(path.read_bytes()).hexdigest() != hashval:
                raise ValueError(path.name)
            book = xlrd.open_workbook(str(path))
            sheet = book.sheet_by_name(book.sheet_names()[0])
            day = date(2018, 1, 1) + timedelta(days=int(path.stem[2:5])-1)
            for j in range(1, sheet.nrows):
                marks = [round(sheet.cell_value(j, k)*60000) for k in range(4, sheet.ncols)
                         if sheet.cell_value(j, k) != ""]
                flag = sheet.cell_value(j, 1)
                dates[day].append(dict(tag=path.stem[:6], rec=path.stem, row=j+1, first=marks[0],
                                       g=[b-a for a, b in pairwise(marks)], wearer=flag == 1,
                                       other=flag == 0, animal=1))
            sheets += 1
    assert sheets == 27
    return dates


def cases(day,rows,gate,thin):
    may = day.year==2018
    tick = 60000 if may else 10**7
    weights = Counter(r["tag"] for r in rows if r["wearer"] and r["animal"]!=9999
                      and r["g"] and "_" in r["rec"])
    tag = min((r["tag"] for r in rows),key=lambda t:(-weights[t],t))
    recordings = defaultdict(list)
    for c in rows:
        if may or (c["tag"]==tag and "_" in c["rec"]):
            recordings[c["rec"]].append(c)
    queue = []
    for rec,group in recordings.items():
        if rec in ("sw140b_Coda_27","sw143a_Coda_8"):
            continue
        seq = sorted(group,key=lambda r:r["first"])
        onsets = [r["first"] for r in seq]
        for k in range(2,len(seq)):
            p,a,b = tri = seq[k-2:k+1]
            if not (p["wearer"] and a["other"] and b["wearer"]):
                continue
            if p["animal"]!=b["animal"] or p["animal"]==9999:
                continue
            if any(onsets.count(c["first"])!=1 or len(c["g"])<3 or
                   100*min(c["g"][:3])<tick for c in tri):
                continue
            pa = a["first"]-p["first"]
            ab = b["first"]-a["first"]
            if pa<=sum(p["g"]) or max(pa,ab)>30*tick:
                continue
            new = 20*(ab-sum(a["g"]))<tick
            boundary = ab-sum(a["g"][:3])+sum(b["g"][:2])
            if gate=="end" and new or gate=="opening" and 20*boundary<tick:
                continue
            if any(c["tag"]!=v["tag"] and (may or c["wearer"] and v["wearer"])
                   and len(c["g"])==len(v["g"])
                   and 500*max(abs(x-y) for x,y in zip(c["g"],v["g"]))<tick
                   for c in tri for v in rows):
                continue
            key = (rec,*(r["row"] for r in tri))
            order = (rec,b["first"]) if may else (b["first"],rec)
            queue.append((order,key,tuple(c["g"] for c in tri),pa,ab,new,tick))
    seen,output = set(),{}
    for order,key,*case in sorted(queue):
        items = {(key[0],i) for i in key[1:]}
        if thin and seen & items:
            continue
        seen |= items
        output[key] = case
    return output


def row(case,rule,donor=None):
    (p,a,b),pa,ab,new,tick = case
    if donor is None:
        donor = a[2]
    ref = sorted(p[:3])[1]
    control = [ref,ref] if rule=="median" else [max(a[:2]),max(b[:2])]
    def event(intervals,gap):
        earlier = p[:3] if rule=="median" else intervals[:2]
        return int(sum(v<gap for v in earlier)>=2)
    z = [log(v)-log(tick) for v in p[:3]+[sum(p)]+a[:2]+b[:2]+[pa,ab,ref]]
    z.append(log(len(p)+1))
    for v in b[:2]:
        z.extend([log(v)-log(control[1]),int(v>control[1])])
    flag = event(a,donor)
    smooth = [log(donor)-log(tick),log(donor)-log(control[0])]
    return (z,z+[flag],z+smooth,z+smooth+[flag]),event(b,b[2]),flag


def fit(train,k):
    x = [r[0][k] for r in train]
    sd = [s if s>=1e-12 else 1 for s in map(pstdev,zip(*x))]
    mat = np.c_[np.ones(len(x)),x]
    penalty = np.diag([0]+sd)*np.sqrt(10)
    rhs = [v[1] for v in train]+[0]*(len(sd)+1)
    q,r = np.linalg.qr(np.vstack((mat,penalty)))
    beta = np.linalg.solve(r,q.T@rhs)
    return lambda features: min(1.,max(0.,np.dot([1]+features[k],beta))),beta[-1]*sd[-1]


def check(table,root,manifest=Path(__file__).with_name("inputs.sha256")):
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from threshold_transfer import build
    data = records(table,root,manifest)
    for gate,thin,rule,allrows in build(table,root,manifest):
        panels = {day.isoformat():cases(day,rows,gate,thin) for day,rows in data.items()}
        panels = {k:v for k,v in panels.items() if len(v)>=2}
        assert set(panels)==set(allrows)
        largest = n = 0
        for day,group in panels.items():
            control = {r[0]:r[1:] for r in allrows[day]}
            assert set(control)==set(group) and len(control)==len(allrows[day])
            train = [row(z,rule) for d,seq in panels.items()
                     if d<"2018" and d!=day for z in seq.values()]
            const = fmean(r[1] for r in train)
            models = [fit(train,k) for k in range(4)]
            full,beta = models[-1]
            for key,item in group.items():
                x,y,flag = row(item,rule)
                losses = [(f(x)-y)**2 for f,_ in models]
                others = [row(item,rule,alt[0][1][2]) for k,alt in group.items() if k!=key]
                change = int(any(v[2]!=flag for v in others))
                donor = fmean((full(v[0])-y)**2 for v in others)
                check = (item[3],y,flag,change,*losses,(const-y)**2,donor,beta)
                error = max(abs(a-b) for a,b in zip(check,control[key],strict=True))
                assert error<1e-9,(gate,rule,thin,key,error)
                largest = max(largest,error)
                n += 1
        print("checked",gate,thin,rule,n,largest)


if __name__=="__main__":
    check(*map(Path,sys.argv[1:]))
