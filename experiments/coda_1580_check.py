"""Forecast width for total duration. Adapted T-1549 check source reader and copy test."""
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
        if panel=="trim" and rec in ("sw140b_Coda_27","sw143a_Coda_8"):
            continue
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
    def midpoint(t):
        g = gaps(t)
        j = len(g)//2
        return Fraction(sum(g[:j])+sum(g[:len(g)-j]),2*sum(g))

    out = []
    for rec,rows in sorted(by_file.items()):
        latest = {}
        last = None
        pending = None
        for i,role,t in sorted(rows,key=lambda r:r[2][0]):
            if (rec,i) in disputed or not role or len(t)<2 or min(gaps(t))<=0:
                latest.clear()
                last = pending = None
                continue
            if pending:
                b,t0,u,day,cell,flag,loc = pending
                if role==b and t0<t[0]<=t0+4000000000:
                    out.append((day,cell,flag,t[-1]-t[0]-u,loc+(i,)))
                pending = None
            if last and last[0]!=role and role in latest:
                _,j,b = last
                m,a = latest[role]
                if (len(a)>=3 and len(t)>=3 and a[-1]<t[0] and b[-1]<t[0]
                        and t[0]-a[0]<=30000000000):
                    flag = int(10*abs(midpoint(t)-midpoint(a))>1)
                    span = b[-1]-b[0]
                    key = int(len(b)>=6),int(span>10**9),int(t[-1]-b[0]>2*10**9)
                    pending = last[0],t[-1],span,rec[:5],key,flag,(rec,m,j,i)
            latest[role] = i,t
            last = role,i,t
    return out


def validate(panel,rows,paired):
    for date in sorted({r[0] for r in rows}):
        test = [r for r in rows if r[0]==date]
        train = [r for r in rows if r[0]!=date]
        def quantile(data):
            errors = sorted(abs(x[3]) for x in (data if len(data)>=5 else train))
            return errors[-1-len(errors)//5]
        freq = Counter()
        n = 0
        for key in sorted({r[1] for r in test}):
            narrow = [x for x in test if x[1]==key]
            h = quantile([r for r in train if r[1]==key])
            size = quantile([r for r in train if r[1][0]==key[0]])
            if paired:
                groups = [[i for i,r in enumerate(narrow) if r[2]==v] for v in (0,1)]
                indices = sorted(i for pair in zip(*groups) for i in pair)
            else:
                indices = range(len(narrow))
            for j,i in enumerate(indices):
                _,_,f,delta,loc = narrow[i]
                u = narrow[indices[(j+1)%len(indices)]][2]
                v = narrow[indices[j-1]][2]
                values = [h]+[Fraction(5 if z else 3,4)*h for z in (f,u,v,1-f)]+[size]
                miss = [int(not -w<=delta<=w) for w in values]
                n += 1
                for k,b in enumerate(miss):
                    freq[k] += b
                print("case",panel,paired,date,*loc,*key,f,delta,h,size,u,v,*miss)
        if n:
            print("day",panel,paired,date,n,*(f"{freq[k]/n:.8f}" for k in range(6)))


if __name__=="__main__":
    for panel,path in zip(("S01","S04","trim"),sys.argv[1:]+[sys.argv[2]],strict=True):
        data = reconstruct(panel, Path(path))
        for paired in (0,1):
            validate(panel,data,paired)
