"""Direct pairwise screen reconstruction and equal-index triples by midpoint."""
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
from itertools import combinations, product
from math import log, cos, sin, asin, radians, dist
from statistics import fmean
from pathlib import Path
import csv
import sys


def parse(path):
    if sha256(path.read_bytes()).hexdigest()!="96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf":
        raise ValueError("S02 v2")
    data = {}
    position = 0
    with path.open(encoding="utf-8-sig") as f:
        lines = csv.reader(f)
        next(lines)
        for r in lines:
            try:
                day = datetime.strptime(r[6],"%Y-%m-%d").date()
            except ValueError:
                continue
            position += 1
            if any(r[k] in ("","#N/A") for k in (0,2,7,8)):
                continue
            g,h = map(Decimal,r[12:14])
            if int(r[10])<3 or min(g,h)<=0:
                continue
            data[position] = ((day,r[0],r[2],int(r[10])), (Decimal(r[7]),Decimal(r[8])),
                              r[3],log((g+h)/2),r[4])
    return data


def point(pos):
    lat,lon = map(radians,pos)
    return cos(lat)*cos(lon),cos(lat)*sin(lon),sin(lat)


def original(rows):
    cells = defaultdict(lambda:defaultdict(list))
    for group,site,tag,value,area in rows.values():
        cells[group][site].append((value,area))
    all_days = [defaultdict(list) for _ in range(3)]
    for group,sites in cells.items():
        usable = {s:events for s,events in sites.items() if len(events)>=2}
        compare = [[],[],[]]
        for p,q in combinations(usable,2):
            a,b = [[w for w,r in usable[k]] for k in (p,q)]
            within = [fmean(abs(i-j) for i,j in combinations(v,2)) for v in (a,b)]
            observed = fmean(abs(i-j) for i,j in product(a,b))-fmean(within)
            compare[0].append(observed)
            if all(r not in ("GAL","","#N/A")
                   for site in (p,q) for _,r in usable[site]):
                compare[1].append(observed)
            if 12742*asin(dist(point(p),point(q))/2)>=5:
                compare[2].append(observed)
        for k,scores in enumerate(compare):
            if scores:
                all_days[k][group[0]].append(fmean(scores))
    for name,daily in zip(("all","nonGAL","5 km"),all_days):
        print("original",name,"cells dates gain",sum(map(len,daily.values())),len(daily),
              fmean(map(fmean,daily.values())))


def select(data):
    groups = defaultdict(list)
    for i,(stratum,site,tag,value,area) in data.items():
        groups[stratum,tag].append(i)
    triples = {}
    for group,ids in groups.items():
        support = Counter(data[i][1] for i in ids)
        ids = [i for i in ids if support[data[i][1]]>=2]
        choices = defaultdict(list)
        active = set(ids)
        for low,high in combinations(ids,2):
            if (low+high)%2:
                continue
            center = (low+high)//2
            if center not in active:
                continue
            left,base,right = [data[i][1] for i in (low,center,high)]
            if left==right or base not in (left,right):
                continue
            a,b = (low,high) if base==left else (high,low)
            choices[center].append((high-low,a,b))
        for center,options in choices.items():
            _,a,b = min(options)
            v = data[center][3]
            triples[center] = (a,b,abs(data[a][3]-v),abs(data[b][3]-v),group)
    return triples


def evaluate(triples):
    cells = defaultdict(list)
    for _,_,x,y,key in triples.values():
        cells[key].append((x,y))
    by_date = defaultdict(list)
    for (cell,tag),pairs in cells.items():
        by_date[cell[0]].append(list(map(fmean,zip(*pairs))))
    scores = [list(map(fmean,zip(*v))) for v in by_date.values()]
    print("matched",len(triples),len(cells),len(by_date),*map(fmean,zip(*scores)),
          "gain",fmean(y-x for x,y in scores),"wins",sum(x<y for x,y in scores))


def check(triples,path):
    pending = triples.copy()
    with path.open(newline="") as f:
        lines = csv.reader(f,delimiter="\t")
        next(lines)
        for i,j,k,date,x,y in lines:
            a,b,p,q,key = pending.pop(int(i))
            if (int(j),int(k),date)!=(a,b,str(key[0][0])) or max(abs(float(x)-p),abs(float(y)-q))>1e-10:
                raise ValueError("row disagreement")
    if pending:
        raise ValueError("missing triples")
    print("verified all neighbors and errors")


data = parse(Path(sys.argv[1]))
original(data)
matched = select(data)
evaluate(matched)
outside = {i for i,v in data.items() if v[4] not in ("", "#N/A", "GAL")}
print("all three outside GAL")
evaluate({i:v for i,v in matched.items() if {i,v[0],v[1]} <= outside})
if len(sys.argv)>2:
    check(matched,Path(sys.argv[2]))
