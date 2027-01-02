import csv
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from hashlib import sha256
from pathlib import Path

CAT = Path(__file__).resolve().parents[1] / "coda-catalogue"
PIN = {
    "codas-gulf": "d2f5cd43c3e43d2eba0574e1cc7d5ae45539f787be32954cad687e2ee63a686d",
    "codas-pacific": "f864edb935565e52db42521b99765321286f25642205945617fa9213c941c944",
    "left-out-gulf": "525a15b47cc93d01d28c8526abef15eb4c3c30ffb822ba3867dcfde79a816d41",
    "left-out-pacific": "26dba9e1d744f7e61e529a8678dbb6d6b20bfeebd88bed7884091c608fd1fad3",
}


def catalogue(sea, extra, include_left=False):
    rows, days = [], set()
    for name in (["codas", "left-out"] if include_left else ["codas"]):
        key = f"{name}-{sea}"
        raw = (CAT / f"{key}.csv").read_bytes()
        if sha256(raw).hexdigest() != PIN[key]:
            raise ValueError(key)
        for r in csv.DictReader(raw.decode().splitlines()):
            r["date"] = date.fromisoformat(r["recording"][:8])
            r["day"] = date.fromisoformat(r["utc"][:10]) if r["utc"] else r["date"]
            days.update([r["date"], r["day"]])
            r["n"] = int(r["nClicks"])
            r["g"] = tuple(int(Decimal(r[f"ICI{i}"]) * 10000) for i in range(1, r["n"]))
            rows.append(r)
    days.update(r["date"] for r in extra)
    group, end = {}, {}
    last = None
    for d in sorted(days):
        if last is None or (d - last).days > 1:
            first = d.isoformat()
        group[d] = first
        end[first] = d.isoformat()
        last = d
    good = []
    for r in rows:
        if "s9" in r["recorder"].lower() and sea == "gulf" and r["date"] >= date(2020, 4, 2):
            continue
        if min(r["g"]) > 0:
            r["block"] = group[r["date"]]
            good.append(r)
    print(sea, "input", len(rows), "removed for faults or invalid gaps", len(rows)-len(good))
    print("calendar blocks (start through end)", " ".join(f"{k}/{v}" for k,v in end.items()))
    for r in extra:
        r["block"] = group[r["date"]]
    return good


def turn(g):
    k = g.index(min(g))
    return (0 < k < len(g)-1 and 4 * max(g) >= 5 * min(g)
            and all(a > b for a, b in zip(g[:k], g[1:]))
            and all(a < b for a, b in zip(g[k:], g[k+1:])))


from bisect import bisect_left,bisect_right
from statistics import mean
import sys


def alternative(path):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != "c0446f7e10a45350dbbea2b7f720c212091f3abffa5a4694a0d842bc6922ea5d":
        raise ValueError("wrong reader table")
    out = defaultdict(list)
    for i,r in enumerate(csv.DictReader(raw.decode().splitlines()),2):
        g = tuple(Decimal(x)*10 for x in r["gaps_ms"].split())
        assert len(g)==int(r["clicks"])-1 and min(g)>0 and 5<=len(g)<=7
        d = date.fromisoformat(r["recording"][:8])
        out[r["sea"]].append(dict(r,date=d,g=g,coda=i))
    return out


def matches(a,b,allowed,offset):
    name = lambda row: row["recording"]
    def tick(row):
        return Decimal(row["start_s"])*10000
    sorted_b = defaultdict(list)
    for j,r in enumerate(b):
        sorted_b[name(r)].append((tick(r)+offset,j))
    for z in sorted_b.values():
        z.sort()
    edges = set()
    for i,r in enumerate(a):
        f = name(r)
        if f in allowed:
            z,t = sorted_b[f],tick(r)
            low,high = bisect_left(z,(t-20,-1)),bisect_right(z,(t+20,len(b)))
            edges.update((i,j) for _,j in z[low:high])
    # Recount directly within files, avoiding start indexing.
    check = {(i,j) for i,x in enumerate(a) if name(x) in allowed
             for j,y in enumerate(b) if name(x)==name(y) and abs(tick(x)-tick(y)-offset)<=20}
    assert check==edges
    na,nb = Counter(i for i,j in edges),Counter(j for i,j in edges)
    return sorted((i,j) for i,j in edges if na[i]==nb[j]==1)


def evaluate(a,b,links):
    totals = []
    for rows in (a,b):
        for r in rows:
            r["turn"] = int(turn(r["g"]))
        totals.append(mean(r["turn"] for r in rows))
    common = Counter((a[i]["turn"],b[j]["turn"]) for i,j in links)
    shared_a,shared_b = {i for i,j in links},{j for i,j in links}
    print("all sizes",len(a),len(b),"hits",sum(r["turn"] for r in a),sum(r["turn"] for r in b))
    print("common",len(links),dict(common))
    if not links:
        return
    for same in [True,False]:
        pairs = [(i,j) for i,j in links if (len(a[i]["g"])==len(b[j]["g"]))==same]
        diff = [(a[i]["coda"],b[j]["coda"]) for i,j in pairs if a[i]["turn"]!=b[j]["turn"]]
        print("same length",same,"pairs, disagreements, example locators",len(pairs),len(diff),diff[:2])
    joint = []
    for rows,ids in [(a,shared_a),(b,shared_b)]:
        joint.append(mean(rows[i]["turn"] for i in ids))
        outer = [r["turn"] for i,r in enumerate(rows) if i not in ids]
        print("unmatched hits, rows, rate",sum(outer),len(outer),round(mean(outer),6) if outer else None)
    parts = totals[0]-joint[0],joint[0]-joint[1],joint[1]-totals[1]
    assert abs(parts[1]-(common[1,0]-common[0,1])/len(links))<1e-10
    print("full difference and three terms",round(totals[0]-totals[1],6),
          *[round(z,6) for z in parts])
    by_date = defaultdict(list)
    for i,j in links:
        assert a[i]["block"]==b[j]["block"]
        by_date[a[i]["block"]].append(a[i]["turn"]!=b[j]["turn"])
    count = common[1,0]+common[0,1]
    print("all disagreement fraction",round(count/len(links),6))
    for d,val in sorted(by_date.items()):
        print(d,"different, n",sum(val),len(val),"omitted",
              round((count-sum(val))/(len(links)-len(val)),6) if len(links)>len(val) else None)


other = alternative(sys.argv[1])
for sea in ["gulf","pacific"]:
    b = other[sea]
    rows = catalogue(sea,extra=b)
    a = [r for r in rows if r["grade"]=="clear" and 6<=r["n"]<=8]
    groups = defaultdict(set)
    for r in rows:
        groups[r["recording"]].add(r["recorder"])
    allowed = {k for k,z in groups.items() if len(z)==1}
    print("grade or length exclusions",len(rows)-len(a),"ambiguous files",len(groups)-len(allowed))
    print("shifted pairs",len(matches(a,b,allowed,10000)))
    evaluate(a,b,matches(a,b,allowed,0))
