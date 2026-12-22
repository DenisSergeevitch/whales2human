"""T-1100. Independent CSV and worksheet XML replay using integer ratios."""
import csv
import hashlib
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from datetime import datetime, date
from fractions import Fraction as F
from pathlib import Path
from statistics import mean
from zipfile import ZipFile


def stamp(path,expected):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=expected:
        raise ValueError(path)


def pacific(path):
    stamp(path,"96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf")
    with path.open(encoding="utf-8-sig") as f:
        rows = csv.reader(f)
        next(rows)
        for r in rows:
            if r[0] in ("","NA","#N/A") or not r[4] or int(r[10]) not in (7,8,9,10):
                continue
            try:
                d = datetime.strptime(r[6],"%Y-%m-%d").date()
            except ValueError:
                continue
            if str(d.year)==r[5]:
                yield (r[0],r[4]),d,r[12:11+int(r[10])]


def caribbean(path):
    stamp(path,"0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8")
    with ZipFile(path) as z:
        # In this pinned workbook FULL maps to sheet2 via rId2.
        texts = ["".join(t.itertext()) for t in ET.fromstring(z.read("xl/sharedStrings.xml"))]
        with z.open("xl/worksheets/sheet2.xml") as f:
            for _,el in ET.iterparse(f):
                if not el.tag.endswith("}row"):
                    continue
                fields = {}
                for cell in el:
                    col = re.sub("[0-9]","",cell.get("r",""))
                    v = cell.findtext("{*}v")
                    if v is not None:
                        fields[col] = texts[int(v)] if cell.get("t")=="s" else v
                el.clear()
                if fields.get("M") not in ("7","8","9","10"):
                    continue
                group = fields.get("F","")
                if not group or group=="UNK" or "-" in group:
                    continue
                d = date(*(int(fields[col]) for col in "GHI"))
                columns = "OPQRSTUVW"[:int(fields["M"])-1]
                yield group,d,[fields.get(col,"0") for col in columns]


def find_peak(gaps):
    # Each possible peak must beat every other ratio, using cross products.
    pairs = [(gaps[j],gaps[j-1]) for j in range(1,len(gaps))]
    for i,(x,y) in enumerate(pairs):
        if 5*x>=6*y and all(10*x*b>=11*y*a for j,(a,b) in enumerate(pairs) if j!=i):
            return i+2
    return None


def index_calls(rows,variant):
    seen = defaultdict(list)
    grouped = defaultdict(list)
    for g,d,values in rows:
        if variant=="recent" and d.year<2019:
            continue
        n = len(values)+1
        iv = [int(F(x or "0")*1_000_000+F(1,2)) for x in values]
        if not all(v>=15000 for v in iv):
            continue
        bank = seen[d,n]
        if variant!="all" and any(all(-2000<x-y<2000 for x,y in zip(gaps,iv)) for gaps in bank):
            continue
        bank.append(iv)
        peak = find_peak(iv)
        if peak:
            ordered = sorted(iv)
            twice = ordered[(n-1)//2]+ordered[(n-2)//2]
            grouped[g,n].append((d,twice,peak))
    return grouped


def predict(candidates,day,tempo,median):
    matches = [(d,click) for d,t,click in candidates if d<day and 4*tempo<=5*t and 4*t<=5*tempo]
    if not matches:
        return None
    counts = Counter(d for d,x in matches)
    weighted = sorted((x,F(1,len(counts)*counts[d])) for d,x in matches)
    if not median:
        return sum(x*w for x,w in weighted)
    mass = 0
    for x,w in weighted:
        mass += w
        if mass>=F(1,2):
            return F(x)


def fmt(vals):
    return " ".join(f"{float(v):.8f}" for v in vals)


def replay(key,source,variant):
    groups = index_calls(source,variant)
    rows = defaultdict(list)
    for (g,n),data in groups.items():
        if n==7:
            continue
        for day,tempo,actual in data:
            from7 = predict(groups.get((g,7),()),day,tempo,variant=="median")
            same = predict(data,day,tempo,True)
            if from7 is None or same is None:
                continue
            offset = F(n-7,6)*(from7-1)
            left = from7-actual
            errors = (abs(left+offset),abs(left),abs(left+n-7),abs(same-actual))
            rows[day].append((g,errors))
    days = sorted(rows,reverse=True)
    half = len(days)//2
    for phase,dates in (("early",days[half:]),("late",days[:half])):
        n = sum(len(rows[d]) for d in dates)
        locations = len({g for d in dates for g,_ in rows[d]})
        if not dates:
            print(key,variant,phase,"empty")
            continue
        daily = [[mean(loss[k] for g,loss in rows[d]) for k in range(4)] for d in dates]
        mu = [mean(v) for v in zip(*daily)]
        print(key,variant,phase,"rows",n,"dates",len(dates),"groups",locations,"means",fmt(mu))
        gains = [v-mu[0] for v in mu[1:]]
        print("gains",fmt(gains))
        if len(dates)>1:
            omit = [[(len(dates)*v-x+entry[0])/(len(dates)-1) for v,x in zip(gains,entry[1:])]
                    for entry in daily]
            print("omit min",fmt(map(min,zip(*omit))),"max",fmt(map(max,zip(*omit))))


if __name__=="__main__":
    for i,(key,reader) in enumerate([("S02",pacific),("S28V",caribbean)],1):
        records = list(reader(Path(sys.argv[i])))
        for variant in ["main","all","median"]+(["recent"] if i==2 else []):
            replay(key,records,variant)
