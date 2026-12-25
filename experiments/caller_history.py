"""Exploratory date-held-out behavioural identification on pre-tag-era recordings."""
import csv
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from hashlib import sha256
from math import dist
from pathlib import Path
from statistics import median, mean
import sys
import xml.etree.ElementTree as ET
import zipfile


def original(path):
    assert sha256(path.read_bytes()).hexdigest()=="eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29"
    out={}
    with zipfile.ZipFile(path) as book:
        ss=[''.join(t.text or '' for t in s.iter() if t.tag.endswith('}t'))
            for s in ET.fromstring(book.read("xl/sharedStrings.xml"))]
        with book.open("xl/worksheets/sheet1.xml") as sheet:
            for _,r in ET.iterparse(sheet,events=("end",)):
                if not r.tag.endswith("}row") or r.get("r")=="1":
                    continue
                row={}
                for c in r.findall("./{*}c"):
                    field=c.get("r").rstrip("0123456789")
                    if field in ("A","B","C","E","F","G","H","AU","AW","AX"):
                        v=c.findtext("./{*}v")
                        row[field]=ss[int(v)] if c.get("t")=="s" else v
                r.clear()
                if row.get("A") and int(row["A"])<=4930:
                    assert row["A"] not in out
                    out[row["A"]]=row
    return out


def history(data):
    src=data/"S01/DominicaCodas.csv"
    assert sha256(src.read_bytes()).hexdigest()=="53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
    book=original(data/"voice/Results.xlsx")
    with src.open(encoding="utf-8-sig") as f:
        rows=[r for r in csv.DictReader(f) if int(r["codaNUM2018"])<=4930]
    assert len(rows)==len(book)==4930
    selected=[]
    recording=defaultdict(set)
    flags=Counter()
    for r in rows:
        k=r["codaNUM2018"]
        y=book[k]
        who=r["IDN"]
        if not who.isdecimal() or int(who)<=0:
            flags["no single ID"]+=1
            continue
        if r["CodaType"] not in ("1+1+3","5R1") or int(r["nClicks"])!=5:
            flags["other type"]+=1
            continue
        g=[float(r[f"ICI{i}"]) for i in range(1,5)]
        d=(datetime(1899,12,30)+timedelta(days=int(y["AX"]))).strftime("%d/%m/%Y")
        if (d!=r["Date"] or y["C"]!="5" or y["AW"]!=who or y["AU"]!=r["Unit"]
                or not y["B"] or min(g)<=0 or max(abs(float(y[c])-v) for c,v in zip("EFGH",g))>1e-8):
            flags["metadata/gap disagreement"]+=1
            continue
        recording[y["B"]].add(d)
        selected.append((r["CodaType"],d,r["Unit"],who,g,y["B"],k))
    print("history",len(rows),dict(flags),"crosschecked",len(selected),"recordings",len(recording),
          "multiday recording IDs",sum(len(v)>1 for v in recording.values()))
    return selected


def median_profile(series):
    return [median(v) for v in zip(*series)]


def score(rows,kind,details):
    def features(g):
        return g,[x/sum(g) for x in g],[sum(g)]
    items=[t for t in rows if t[0]==kind]
    total=Counter()
    result=defaultdict(list)
    byunit=defaultdict(list)
    recs=set()
    people=set()
    for date,unit in sorted({(x[1],x[2]) for x in items}):
        day_recs={r[5] for r in rows if r[1]==date}
        train=defaultdict(lambda:defaultdict(list))
        for _,d,u,y,g,rec,i in items:
            if u==unit and d!=date and rec not in day_recs:
                train[y][d].append(features(g))
        counts={k:sum(map(len,h.values())) for k,h in train.items()}
        names=sorted(k for k in train if len(train[k])>=2 and counts[k]>=5)
        centers=[{k:median_profile([median_profile([a[j] for a in s]) for s in train[k].values()])
                  for k in names} for j in range(3)]
        for _,d,u,y,g,rec,i in items:
            if unit!=u or d!=date:
                continue
            if len(names)<2:
                total["small-gallery"]+=1
            elif y not in names:
                total["unknown"]+=1
            else:
                preds=[min(names,key=lambda k:dist(f,cs[k])) for f,cs in zip(features(g),centers)]
                preds.append(min(names,key=lambda k:(-counts[k],k)))
                outcome=[int(k==y) for k in preds]+[1/len(names)]
                result[d].append(outcome)
                byunit[u].append(outcome)
                recs.add(rec)
                people.add(y)
                total[len(names)]+=1
                if details:
                    print("hist",kind,d,u,i,y,",".join(names),*preds)
    print(kind,"input",len(items),"screens",dict(total),"dates",len(result),
          "units",len(byunit),"recordings",len(recs),"IDs",len(people))
    if result:
        def fmt(values):
            return " ".join(f"{x:.4f}" for x in values)
        all_cases=[v for sub in result.values() for v in sub]
        daily={k:list(map(mean,zip(*v))) for k,v in result.items()}
        print("gaps shape span majority chance, totals",len(all_cases),fmt(map(sum,zip(*all_cases))))
        print("mean/day",fmt(map(mean,zip(*daily.values()))))
        if len(result)>1:
            gains=[v[0]-v[3] for v in daily.values()]
            omit=[(sum(gains)-x)/(len(gains)-1) for x in gains]
            print("drop one test day vs majority",fmt([min(omit),max(omit)]))
        for k,v in sorted(byunit.items()):
            print("unit",k,len(v),fmt(map(sum,zip(*v))))
        for k,v in sorted(daily.items()):
            print("date",k,len(result[k]),fmt(v))


if __name__=="__main__":
    sample=history(Path(sys.argv[1]))
    for kind in ("5R1","1+1+3"):
        score(sample,kind,"--details" in sys.argv)
