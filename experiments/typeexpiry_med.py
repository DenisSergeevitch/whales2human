"""T-782. Independent surveys with different grouping labels and geographic scale."""
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal as D, ROUND_FLOOR
from hashlib import sha256
from pathlib import Path
import csv
import runpy
import sys

import numpy as np

old = runpy.run_path(str(Path(__file__).with_name("typeexpiry.py")))
MED = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
PAC = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"


def source(path, pin):
    if sha256(path.read_bytes()).hexdigest() != pin:
        raise ValueError(path.name)
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def audit(med, pac):
    def fingerprint(day, r):
        return (day,int(r["nclicks"]),*[round(D(r[k] or "0"),3) for k in ("ICI1","ICI2")])
    def md(r):
        return date(*(int(r[k]) for k in ("year","month","day")))
    a = Counter(fingerprint(md(r),r) for r in med)
    b = Counter()
    for r in pac:
        try:
            d = date.fromisoformat(r["date"])
        except ValueError:
            continue
        b[fingerprint(d,r)] += 1
    print("shared days, fingerprint multiset overlap",
          len({x[0] for x in a}&{x[0] for x in b}), (a&b).total())
    print("full repeated rows",len(med)-len({tuple(r.values()) for r in med}))
    print("candidate key repeats",len(med)-len({(r["grpvar"],r["file"],r["codanum"]) for r in med}))
    for rows, name in [(med,"long"), (pac,"longitude")]:
        x = [float(r[name]) for r in rows if r[name] not in ("","#N/A","NA","Unk")]
        print("longitudes",len(x),min(x),max(x))
    print("dialect and area",Counter((r['dialectname'],r['loc']) for r in med))


def group(rows,width,offset,clean):
    by = defaultdict(list)
    exclusions = Counter()
    for r in rows:
        d = r["dialectname"]
        if d not in ("slow","fast"):
            exclusions["unassigned"] += 1
            continue
        if clean and r["codacontam"]!="clean":
            exclusions["contaminated"] += 1
            continue
        if int(r["nclicks"])<3 or min(D(r[k] or "0") for k in ("ICI1","ICI2"))<=0:
            exclusions["short"] += 1
            continue
        day = date(*(int(r[k]) for k in ("year","month","day")))
        xy = [D(r[k]) for k in ("lat","long")]
        if not all(x.is_finite() and abs(x)<=bound for x,bound in zip(xy,(90,180))):
            exclusions["coordinate"] += 1
            continue
        region = r["loc"]
        if width:
            region = tuple(int((x/D(width)+D(offset)).to_integral_value(rounding=ROUND_FLOOR)) for x in xy)
        label = r["codatype"]
        by[d,day.year].append((label if label!="NA" else "",day,region))
    print("retained",sum(map(len,by.values())),dict(exclusions))
    return by


def report(rows):
    cells = defaultdict(list)
    for r in rows:
        cells[r[:2]].append(r[10]-r[11])
    if not cells:
        print("no evaluable pairs")
        return
    values = {k:np.mean(x) for k,x in cells.items()}
    years = sorted({y for d,y in cells})
    dialects = sorted({d for d,y in cells})
    print("groups", [(k,len(cells[k]),round(v,6)) for k,v in sorted(values.items())])
    for index,codes in enumerate((dialects,years)):
        if len(codes)>1:
            print("omissions",[(k,round(np.mean([v for a,v in values.items() if a[index]!=k]),6)) for k in codes])
    groups = [[v for (d,y),v in values.items() if y==year] for year in years]
    a,b = np.array(list(map(sum,groups))),np.array(list(map(len,groups)))
    take = np.random.default_rng(78235).integers(len(years), size=(10000,len(years)))
    print("conditional interval",np.quantile(a[take].sum(1)/b[take].sum(1),[.025,.975]))


def main(med, pac, output):
    data = source(med,MED)
    audit(data,source(pac,PAC))
    with output.open("x", newline="") as f:
        writer = csv.writer(f,delimiter="\t")
        for name,width,offset,clean in [("area",None,0,False),("quarter","0.25",0,False),
                                       ("shift","0.25","0.5",False),("half","0.5",0,False),
                                       ("eighth","0.125",0,False),("clean","0.25",0,True)]:
            print("scale",name)
            by = group(data,width,offset,clean)
            rows = old["matching"](by,old["cohorts"](by))
            old["summarize"](rows,"transfer")
            report(rows)
            for row in rows:
                writer.writerow((name,*row))
            if name=="quarter":
                for a,b,s in [(5,6,"counts"),(7,8,"days")]:
                    old["summarize"]([r for r in rows if r[a]==r[b]],"exact "+s)


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
