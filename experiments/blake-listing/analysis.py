"""Blake Escarpment slow endings by previous listing."""
import csv
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from math import log, exp
from pathlib import Path
from statistics import median

PINS = {
    "codas.csv":"ca75e536479e6f54d55bd6f7fb18d5b1d0e281757abed8f5794518d5e0c39120",
    "also-in-the-project.csv":"c1304f83691f0ab99170f50ab487ecaaccbe71da62662a042d65e4d8830b9d6b",
}


def slows(g):
    earlier = g[:-3]
    m = median(g[:-2])
    decision = (log(max(earlier))-log(min(earlier)) < .3 and
                g[-1]/m >= 1.5 and g[-2]/m >= 1.1 and g[-1]>g[-2]>.97*g[-3])
    check = (max(earlier) < exp(.3)*min(earlier) and 2*g[-1]>=3*m and
             10*g[-2]>=11*m and g[-1]>g[-2] and 100*g[-2]>97*g[-3])
    assert decision == check
    return int(check)


def load():
    folder = Path(__file__).resolve().parents[1]/"coda-new-places"
    days,keys,eligible = set(),set(),[]
    for idx,(name,pin) in enumerate(PINS.items()):
        raw = (folder/name).read_bytes()
        if sha256(raw).hexdigest()!=pin:
            raise ValueError(name)
        reasons = Counter()
        for r in csv.DictReader(raw.decode().splitlines()):
            if r["place"]!="Blake Escarpment":
                reasons["other place"] += 1
                continue
            site = (r["recorder"],r["recording"],Decimal(r["start_s"]))
            assert site not in keys
            keys.add(site)
            d = date.fromisoformat(r["date"])
            days.add(d)
            n = int(r["nClicks"])
            g = [int(Decimal(r[f"ICI{i}"])*10000) for i in range(1,n)]
            if 7<=n<=10 and min(g)>0 and median(g)>=900:
                eligible.append((d,n,idx,slows(g)))
                reasons["kept"] += 1
            else:
                reasons["count or gaps"] += 1
        print(name,dict(reasons))
    prev,blocks = None,{}
    for day in sorted(days):
        if prev is None or (day-prev).days>1:
            start = day.isoformat()
        blocks[day] = start
        prev = day
    print("day=block", " ".join(f"{k}={v}" for k,v in blocks.items()))
    return [(blocks[d],n,idx,yes) for d,n,idx,yes in eligible]


def compare(rows,show=False):
    cells = defaultdict(list)
    for _,n,idx,yes in rows:
        cells[n,idx].append(yes)
    weight = hit = expected = 0
    for n in range(7,11):
        a,b = cells[n,0],cells[n,1]
        if show:
            print(n,"new yes, n, previous yes, n",sum(a),len(a),sum(b),len(b))
        if a and b:
            weight += len(a)
            hit += sum(a)
            expected += len(a)*Fraction(sum(b),len(b))
    return (weight,hit,round(float(expected),5),
            round(float(hit/expected),6) if expected else "undefined")


data = load()
for i in [0,1]:
    values = [z for _,_,j,z in data if i==j]
    print("new" if i==0 else "previous",sum(values),len(values))
print("support, hits, standardized expected, ratio",compare(data,True))
for block in sorted({d for d,*_ in data}):
    here = [r for r in data if r[0]==block]
    remain = [r for r in data if r[0]!=block]
    print(block,"hits and rows",sum(z[-1] for z in here),len(here),
          "omitting",compare(remain))
