"""Recount independently using positions in the source files and exact rational times."""
import csv
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from math import log, sqrt, fsum
from pathlib import Path
from statistics import median, mean

root, log_file, score_file = map(Path,sys.argv[1:])


def csvrows(f):
    with f.open(encoding="utf-8-sig") as src:
        return list(csv.DictReader(src))


def interval(x):
    return Fraction(x) * 10**10


def raw(r):
    return [interval(r[f"ICI{k}"]) for k in range(1,int(r["nClicks"]))]


main = dict(enumerate(csvrows(root/"S01/sperm-whale-dialogues.csv"),2))
retag = csvrows(root/"S19A/retagged.csv")
index = defaultdict(list)
for r in retag:
    index[r["Tag"],interval(r["TsTo"])].append(r)


def retrieve(t):
    x = main[t]
    items = [r for r in index[x["REC"][:6],interval(x["TsTo"])]
             if int(r["nClicks"])==int(x["nClicks"]) and raw(x)==raw(r)]
    if not items:
        return None
    assert len(items)==1
    v = [float(items[0][f"IPI{i}"] or 0) for i in range(1,41)]
    valid = [x for x in v if 0<x<float("inf") and x!=65535]
    return median(valid) if len(valid)>=3 else None


def shape(t):
    g=raw(main[t])[:4]
    return [sum(g[:k])/sum(g) for k in (1,2,3)]


def distance(i,j):
    return sum((x-y)**2 for x,y in zip(shape(i),shape(j)))


total = Counter()
picked=[]
for line in log_file.read_text().splitlines():
    f=line.split()
    if f[:2]!=["decision","dev"] or f[8] not in ("A","B","C","outside"):
        continue
    a,b,c,y=map(int,f[3:7])
    elapsed = interval(main[y]["TsTo"])-interval(main[a]["TsTo"])-sum(raw(main[a])[:4])
    assert 3e9 <= elapsed <= 3e10
    x=[retrieve(k) for k in [a,b,c,y]]
    total["observed"]+=1
    if None in x:
        continue
    order=sorted(x[:3])
    if order[1]-order[0]<=.1+1e-10 or order[2]-order[1]<=.1+1e-10:
        continue
    closest=sorted((abs(z-x[-1]),n) for z,n in zip(x,"ABC"))
    if closest[0][0]>.05+1e-10 or closest[1][0]<=.1+1e-10:
        continue
    role=closest[0][1]
    total[role]+=1
    if role=="A":
        continue
    forecast = "C" if distance(a,c)<distance(a,b) else "B"
    total["shape"] += forecast==role
    total["disagree"] += forecast=="C"
    total["shape-on-disagreement"] += forecast==role=="C"
    picked.append(a)
print("From S01 decisions",dict(total),"rows",picked)
assert (total["observed"],total["A"],total["B"],total["C"],total["shape"],
        total["disagree"],total["shape-on-disagreement"]) == (100,14,13,7,9,14,5)

# Recreate vectors using click-wise centering, not the original array implementation.
spec=defaultdict(list)
for r in csvrows(root/"S182C/clickspec.csv"):
    if int(r["clicknum"])<=3:
        s=[log(float(x)) for k,x in list(r.items())[2:] if 1000<=float(k)<=10000 and float(x)>0]
        if len(s)==38:
            m=mean(s)
            spec[r["codanum"]].append([v-m for v in s])
md={r["codanum"]:r for r in csvrows(root/"S58B/codamd.csv") if r["focal"]=="True"}
foc=[r for r in retag if r["Whale"]=="1" and float(r["Focal"] or 0)==1]
tags=defaultdict(list)
names={}
ids=Counter(r["codaNUM2018"] for r in retag)
for r in sorted(foc,key=lambda x:float(x["TsTo"])):
    i=r["codaNUM2018"]
    t=r["Tag"]
    if i not in md or ids[i]!=1 or r["Name"] in ("","UNID") or md[i]["whale"]!=r["Name"]:
        continue
    if int(r["nClicks"])>41 or abs(float(r["Duration"])-float(md[i]["Duration"]))>.001 or len(spec[i])!=3:
        continue
    gaps=raw(r)
    if any(s["Tag"]!=t and s["Tag"][:5]==t[:5] and s["nClicks"]==r["nClicks"]
           and max(abs(x-y) for x,y in zip(gaps,raw(s)))<=20000000 for s in foc):
        continue
    values=[float(r[f"IPI{k}"] or 0) for k in (1,2,3)]
    if min(values)>=1 and max(values)<=7:
        tags[t].append((i,[median(values)]+list(map(mean,zip(*spec[i])))))
        names[t]=r["Name"]


def middle(vectors):
    return list(map(median,zip(*vectors)))


def measure(v,w):
    return sqrt(((v[0]-w[0])*10)**2+fsum((x-y)**2 for x,y in zip(v[1:],w[1:]))/38)


stored={(r["tag"],r["ids"]):r for r in csvrows(score_file)
        if (r["method"],r["unit"],r["panel"])==("combined","five","loo")}
tot=Counter()
for tag,v in tags.items():
    byname=defaultdict(list)
    for t,series in tags.items():
        if len(series)>=5 and t[:5]!=tag[:5]:
            byname[names[t]].append(middle(x for i,x in series))
    base={k:middle(x) for k,x in byname.items()}
    for j in range(len(v)//5):
        seq=v[j*5:j*5+5]
        p=middle(x for i,x in seq)
        (d,u),(other,_)=sorted((measure(p,w),a) for a,w in base.items())[:2]
        issued=abs(base[u][0]-p[0])<=.05 and other-d>.5
        row=stored.pop((tag,",".join(i for i,x in seq)))
        assert (u,str(issued),names[tag])==(row["predicted"],row["gate"],row["name"])
        if names[tag] in base:
            tot["known"]+=1
            tot["right"]+=names[tag]==u
            tot["issued-right"]+=issued and names[tag]==u
        else:
            tot["novel"]+=1
            tot["false"]+=issued
print("Cross-day check",dict(tot),"unmatched rows",len(stored))
assert not stored and (tot["known"],tot["right"],tot["issued-right"],tot["novel"],tot["false"])==(91,65,2,139,54)
