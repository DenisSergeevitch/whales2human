"""Independent reconstruction using decimal timestamps, fractions and sliding pairs."""
from collections import Counter, defaultdict
from csv import reader
from decimal import Decimal
from fractions import Fraction
import hashlib
from itertools import combinations
from pathlib import Path
import sys
import xlrd


def ticks(v):
    return round(Decimal(str(v))*10**9)


def get(panel, source):
    pins = {r.split()[1]:r.split()[0] for r in open("experiments/inputs.sha256")}
    def verify(path,name):
        if hashlib.sha256(path.read_bytes()).hexdigest()!=pins[name]:
            raise ValueError(name)
    if panel=="S01":
        verify(source,"S01/sperm-whale-dialogues.csv")
        with source.open(encoding="utf-8-sig") as f:
            rows = reader(f)
            h = next(rows)
            for n,r in enumerate(rows,2):
                a = [ticks(r[h.index("TsTo")])]
                for i in range(1,int(r[h.index("nClicks")])):
                    a.append(a[-1]+ticks(r[h.index(f"ICI{i}")]))
                yield r[0],n,r[h.index("Whale")],a
    else:
        names = [f for f in pins if f.startswith("S04/") and f.endswith(".xls")]
        assert len(names)==27
        for name in names:
            path = source/Path(name).name
            verify(path,name)
            for j,row in enumerate(xlrd.open_workbook(str(path)).sheets()[0].get_rows(),1):
                if j==1:
                    continue
                a = [ticks(c.value) for c in row[4:] if c.value!=""]
                if len(a)>=2:
                    yield path.stem,j,str(row[1].value),a


def gaps(v):
    return [v[i]-v[i-1] for i in range(1,len(v))]


def reconstruct(panel,source):
    tags = defaultdict(list)
    by_file = defaultdict(list)
    for rec,n,r,t in get(panel,source):
        tags[rec[:6]].append((rec,n,gaps(t)))
        by_file[rec].append((n,r,t))
    disputed = set()
    for a,b in combinations(tags,2):
        if a[:5]!=b[:5]:
            continue
        for x,i,f in tags[a]:
            for y,j,g in tags[b]:
                if len(f)==len(g) and max((abs(u-v) for u,v in zip(f,g)),default=0)<=2000000:
                    disputed.update([(x,i),(y,j)])
    for rounded in [0,1]:
        def quant(v):
            return v if not rounded else [(k+500000)//1000000*1000000 for k in v]
        strata = defaultdict(list)
        for rec,items in sorted(by_file.items()):
            prev = None
            for n,r,t in sorted(items,key=lambda x:quant(x[2])[0]):
                if (rec,n) in disputed or not r:
                    prev = None
                    continue
                t = quant(t)
                old,prev = prev,(n,r,t)
                if not old:
                    continue
                i,a,v = old
                if len(v)<3 or len(t)<2 or r==a or v[-1]>=t[0] or any(j<=0 for j in gaps(v)+gaps(t)):
                    continue
                p = Fraction(v[-1]-v[-3],2)
                if abs(v[-1]+v[-3]-2*v[-2])>p/10:
                    continue
                duration = v[-1]-v[0]
                strata[rec[:5],len(v),duration//100000000].append((rec,i,n,t[0]-v[-1],p))
        days = defaultdict(Counter)
        for (day,_,_),group in sorted(strata.items()):
            for k,(rec,i,n,d,p) in enumerate(group):
                q = group[(k+1)%len(group)][-1]
                counts = [int(abs(d/p-c)<=Fraction(1,5)) for c in [1,Fraction(1,2),Fraction(3,2)]]
                counts.append(int(abs(d/q-1)<=Fraction(1,5)))
                print("case",panel,rounded,day,rec,i,n,d,2*p,2*q,int(p!=q),*counts)
                for view in ["all","movable"]:
                    if view=="all" or p!=q:
                        days[view,day].update(dict(enumerate([1]+counts)))
        for (view,day),values in sorted(days.items()):
            print("day",panel,rounded,view,day,*(values[i] for i in range(5)))


reconstruct("S01",Path(sys.argv[1]))
reconstruct("S04",Path(sys.argv[2]))
