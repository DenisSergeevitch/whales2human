"""Check timing, masses, cases and all losses using a second T-947 reader and QR."""

import sys
from collections import Counter, defaultdict
import csv
from datetime import date, timedelta
from decimal import Decimal
from hashlib import sha256
from itertools import pairwise
from math import log
from pathlib import Path
from fractions import Fraction
from statistics import fmean, pstdev, median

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


def cases(day,rows,thin):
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
            if any(onsets.count(c["first"])!=1 or len(c["g"])<2 or
                   100*min(c["g"][:2])<tick for c in tri):
                continue
            pa = a["first"]-p["first"]
            ab = b["first"]-a["first"]
            if pa<=sum(p["g"]) or max(pa,ab)>30*tick:
                continue
            if 20*(ab-sum(a["g"]))<tick:
                continue
            if any(c["tag"]!=v["tag"] and (may or c["wearer"] and v["wearer"])
                   and len(c["g"])==len(v["g"])
                   and 500*max(abs(x-y) for x,y in zip(c["g"],v["g"]))<tick
                   for c in tri for v in rows):
                continue
            key = (rec,*(r["row"] for r in tri))
            order = (rec,b["first"]) if may else (b["first"],rec)
            queue.append((order,key,tuple(c["g"] for c in tri),pa,ab,tick))
    seen,output = set(),{}
    for order,key,*case in sorted(queue):
        items = {(key[0],i) for i in key[1:]}
        if thin and seen & items:
            continue
        seen |= items
        output[key] = case
    return output


def parts(g):
    n = len(g)
    cdf = [Fraction(0)]
    for k in range(1,4):
        i,r = divmod(n*k,4)
        cdf.append((sum(g[:i])+Fraction(r,4)*g[i])/sum(g))
    cdf.append(Fraction(1))
    masses = [v-u for u,v in pairwise(cdf)]
    # Integrate the final gap alone from the later of 3/4 and its start.
    last = Fraction(g[-1],sum(g))
    piece = last*n*(1-max(Fraction(3,4),Fraction(n-1,n)))
    return masses,[last,piece]


def row(case):
    (p,a,b),pa,ab,tick = case
    (before,ep),(inc,ea),(ret,eb) = map(parts,(p,a,b))
    z = [log(pa)-log(tick),log(pa-sum(p))-log(tick)]
    for g in (a,p):
        z += [log(len(g))]+[log(v)-log(tick) for v in (g[-1],g[0],sum(g))]
    z += list(map(float,before))+[float(before[-1]-Fraction(1,4))]*2
    r = z+list(map(float,ea+ep))
    return (z,r),before[3],inc[3],float(ret[3]-before[3]),(len(p),len(a),len(b))


def fit(rows,j,full):
    x = [d[j]+([float(v-p)] if full else []) for d,p,v,y,n in rows]
    sd = [s if s>=1e-12 else 1 for s in map(pstdev,zip(*x))]
    design = np.c_[np.ones(len(x)),x]
    reg = np.diag([0]+sd)*np.sqrt(10)
    target = [r[3] for r in rows]+[0]*(len(sd)+1)
    q,r = np.linalg.qr(np.vstack((design,reg)))
    beta = np.linalg.solve(r,q.T@target)
    return lambda z: np.dot([1]+z,beta),beta[-1]*sd[-1]


def check(table,root,manifest=Path(__file__).with_name("inputs.sha256")):
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from rear_transfer import build,mass
    raw = records(table,root,manifest)
    for thin,allrows in build(table,root,manifest):
        panels = {d.isoformat():cases(d,rows,thin) for d,rows in raw.items()}
        panels = {d:group for d,group in panels.items() if len(group)>=2}
        assert set(panels)==set(allrows)
        largest = n = 0
        for day,group in panels.items():
            seen = {r[0]:r[1:] for r in allrows[day]}
            assert set(seen)==set(group) and len(seen)==len(allrows[day])
            train = [row(item) for d,batch in panels.items()
                     if d<"2018" and d!=day for item in batch.values()]
            const = median(v[3] for v in train)
            models = [(fit(train,j,False)[0],*fit(train,j,True)) for j in (0,1)]
            test = {key:row(value) for key,value in group.items()}
            for key,(features,p,a,y,counts) in test.items():
                for g in group[key][0]:
                    assert parts(g)[0]==mass(g)
                losses,slopes = [],[]
                for x,(base,aug,slope) in zip(features,models):
                    def err(cue):
                        return abs(aug(x+[float(cue-p)])-y)
                    shift = fmean(err(z[2]) for k,z in test.items() if k!=key)
                    losses.extend([abs(base(x)-y),err(a),shift])
                    slopes.append(slope)
                assert counts==seen[key][0]
                expected = [float(a-p),y,*losses,abs(const-y),abs(y),*slopes]
                error = max(abs(v-w) for v,w in zip(expected,seen[key][1:],strict=True))
                assert error<1e-9,(day,thin,key,error)
                largest = max(largest,error)
                n += 1
        print("verified",thin,n,largest)


if __name__=="__main__":
    check(*map(Path,sys.argv[1:]))
