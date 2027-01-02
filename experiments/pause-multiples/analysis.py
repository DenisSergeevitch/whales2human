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


def catalogue(sea, include_left=False):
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
    return good


from fractions import Fraction
from math import log
from statistics import median


def options(g,pct):
    a,b = min(g[:-1]),max(g[:-1])
    answer = []
    for k in range(3,7):
        lo = max(Fraction(b,100+pct),Fraction(g[-1],k*(100+pct)))
        hi = min(Fraction(a,100-pct),Fraction(g[-1],k*(100-pct)))
        scaled = [k*x for x in g[:-1]] + [g[-1]]
        assert (lo<=hi) == (max(scaled)*(100-pct) <= min(scaled)*(100+pct))
        if lo<=hi:
            answer.append(k)
    return tuple(answer)


def late(g):
    return (log(max(g[:-1]))-log(min(g[:-1])) < .55 and
            4*g[-1]>=9*median(g[:-1]) and g[-1]>=3000)


def describe(cells,pct):
    options_seen = Counter()
    prefix_lost = 0
    actual,control = [],[]
    examples = {}
    for values in cells.values():
        for i,(cid,g) in enumerate(values):
            possible = options(g,pct)
            options_seen[possible] += 1
            examples.setdefault(bool(possible),cid)
            if max(g[:-1])*(100-pct) > min(g[:-1])*(100+pct):
                prefix_lost += 1
            alternatives = [t[-1] for j,(_,t) in enumerate(values) if j!=i]
            if alternatives:
                actual.append(bool(possible))
                control.append(Fraction(sum(bool(options(g[:-1]+(v,),pct))
                                            for v in alternatives),len(alternatives)))
    print(pct,"prefix already fails",prefix_lost,"possibilities",dict(options_seen))
    print("example IDs",examples)
    print("supported, actual yes, expected exchanged",len(actual),sum(actual),
          round(float(sum(control)),4))
    return sum(v for k,v in options_seen.items() if k)


rows = catalogue("gulf")
target = [r for r in rows if 5<=r["n"]<=7]
cells = defaultdict(list)
for r in target:
    if late(r["g"]):
        cells[r["block"],r["n"]].append((r["coda"],r["g"]))
n = sum(map(len,cells.values()))
print("length exclusions",len(rows)-len(target),"eligible",len(target),"late",n)
for pct in [10,5,15]:
    hits = describe(cells,pct)
    print("tolerance",pct,"hits",hits,"of",n)
    drops = []
    for d in sorted({k for k,_ in cells}):
        values = [bool(options(g,pct)) for (b,_),seq in cells.items() if b==d for _,g in seq]
        score = (hits-sum(values))/(n-len(values))
        drops.append((round(score,6),d))
        if pct==10:
            print(d,"hits, n",sum(values),len(values),"omitted",round(score,6))
    print("range",min(drops),max(drops))
