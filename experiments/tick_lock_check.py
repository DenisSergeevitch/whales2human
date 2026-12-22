"""Verify every cell using sorted rank sums and the discrete CDF of a maximum."""
from collections import Counter, defaultdict
from csv import reader
from datetime import datetime
from decimal import Decimal
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from statistics import mean
import sys

SOURCES = [
    ("S782M","67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"),
    ("S02","96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"),
]


def measure(triples):
    n = len(triples)
    edges = n*(n-1)//2
    r,s = Counter(),Counter()
    for i,(a,b,c) in enumerate(triples):
        for u,v,w in triples[:i]:
            r[abs(u-a)] += 1
            s[abs(v-b)] += 1
    acc = left = right = 0
    for stamp in sorted(r.keys() | s.keys()):
        old = left*right
        left += r[stamp]
        right += s[stamp]
        acc += (left*right-old)*stamp
    assert left == right == edges
    def mad(v):
        return F(sum((2*i+1-n)*t for i,t in enumerate(sorted(v))),edges*10**6)
    data = zip(*[(a,b,a+b,a+b+c) for a,b,c in triples])
    return [mad(v) for v in data] + [F(acc,edges*edges*10**6)]


MISSING = ("", "NA", "#N/A")


def group_calls(table, src):
    groups = defaultdict(list)
    untyped = Counter()
    for r in table:
        if src=="S782M":
            if r[4]!="4":
                continue
            day = datetime.strptime(r[18],"%m/%d/%Y").date()
            area, unit, label, g = r[3],r[1],r[22],r[6:9]
        else:
            if r[10]!="4":
                continue
            try:
                day = datetime.strptime(r[6],"%Y-%m-%d").date()
            except ValueError:
                continue
            area, unit, label, g = r[4],r[3],r[2],r[12:15]
        if area in MISSING or unit in MISSING or any(x in MISSING for x in g):
            continue
        vals = list(map(Decimal,g))
        if not all(x.is_finite() and x>0 for x in vals):
            continue
        ticks = tuple(int(x*10**9) for x in vals)
        assert all(x*10**9==v for x,v in zip(vals,ticks))
        key = day.year,str(day),area,unit
        groups[key+("*",)].append(ticks)
        if label in MISSING:
            untyped[key] += 1
        else:
            assert label != "*"
            groups[key+(label,)].append(ticks)
    scored = {k:v for k,v in groups.items() if len(v)>1}
    kept = [n for key,n in untyped.items() if key+("*",) in scored]
    return scored, (sum(untyped.values()),len(untyped),sum(kept),len(kept))


def test_missing():
    # One two-call typed cell. Three more calls only count without types.
    # The last untyped call is the only one in its unit.
    for src,_ in SOURCES:
        rows = []
        for i,label in enumerate(["T","T","","NA","#N/A",""]):
            unit = "solo" if i==5 else "shared"
            row = [""]*23
            if src=="S782M":
                row[1],row[3],row[4],row[18],row[22] = unit,"area","4","01/01/2000",label
                row[6:9] = ["0.1","0.2","0.3"]
            else:
                row[2],row[3],row[4],row[6],row[10] = label,unit,"area","2000-01-01","4"
                row[12:15] = ["0.1","0.2","0.3"]
            rows.append(row)
        cells, coverage = group_calls(rows,src)
        assert coverage==(4,2,3,1) and len(cells)==2
        assert {k[-1]:len(v) for k,v in cells.items()}=={"T":2,"*":5}


def summarize(rows):
    for keep in (4,3,1,0):
        layers = defaultdict(list)
        for key,v in rows.items():
            layers[key[:keep]].append(v)
        rows = {k:list(map(mean,zip(*v))) for k,v in layers.items()}
    print([round(float(x),8) for x in rows[()]])


test_missing()
with Path(sys.argv[3]).open() as f:
    table = reader(f,delimiter="\t")
    next(table)
    source = list(table)
    check = {tuple(row[:5]):row[5:] for row in source}
    assert len(check)==len(source)
for (src,digest),name in zip(SOURCES,sys.argv[1:3]):
    path = Path(name)
    assert sha256(path.read_bytes()).hexdigest()==digest
    results = {True:{},False:{}}
    with path.open(encoding="utf-8-sig",newline="") as f:
        table = reader(f)
        next(table)
        groups, counts = group_calls(table,src)
    print(src,"untyped calls / affected wildcard cells before and after minimum",*counts)
    for key,rows in groups.items():
        score = measure(rows)
        n,*saved = check.pop((src,*key[1:]))
        assert int(n)==len(rows) and len(saved)==len(score)
        assert max(abs(float(x)-float(y)) for x,y in zip(score,saved))<1e-9
        results[key[-1]!="*"][key] = score
    for flag,z in results.items():
        print(src,"typed",flag,len(z),"cells")
        summarize(z)
    # Post hoc sensitivity to exact timing repetitions within typed cells.
    unique = {k: sorted(set(v)) for k,v in groups.items() if k[-1]!="*"}
    subset = {k:measure(rows) for k,rows in unique.items() if len(rows)>1}
    print(src,"post hoc unique timings",len(subset),"cells",len({k[0] for k in subset}),"years")
    summarize(subset)
assert not check
