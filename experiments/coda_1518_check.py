"""Recount B-A-B triples directly and score with exact rational arithmetic."""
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
        labels = defaultdict(list)
        for rec, items in sorted(by_file.items()):
            seq = sorted([(n,r,quant(t)) for n,r,t in items],key=lambda v:v[2][0])
            for (i,b,t),(j,a,v),(k,c,w) in zip(seq,seq[1:],seq[2:]):
                if not b or not a or c!=b or a==b:
                    continue
                if any((rec,num) in disputed for num in (i,j,k)):
                    continue
                if len(t)<3 or len(v)<3 or len(w)<2 or t[-1]>=v[0]:
                    continue
                u,p,q = gaps(t),gaps(v),gaps(w)
                if any(h<=0 for h in u+p+q) or not v[-1]<w[0]<=v[-1]+4*10**9:
                    continue
                def minima(s):
                    return [m for m,h in enumerate(s,1) if h==min(s)]
                base = minima(u)
                if len(base)>1:
                    continue
                nxt = minima(q)
                result = ("size" if len(t)!=len(w) else "tie" if len(nxt)>1 else
                          "earlier" if nxt<base else "later" if nxt>base else "same")
                key = (len(t),base[0],t[-1]-t[0]>10**9,v[0]-t[-1]>10**9)
                flag = int(p[0]>Fraction(sum(p[1:]),len(p)-1))
                labels[rec[:5],len(v)].append(((rec,i,j,k),key,result,flag))
        by_day = defaultdict(list)
        for (day,_), group in sorted(labels.items()):
            flags = [x[-1] for x in group]
            for row,shifted,previous in zip(group,flags[1:]+flags[:1],flags[-1:]+flags[:-1]):
                by_day[day].append((*row,shifted,previous))
        diagnostic = []
        for day, test in sorted(by_day.items()):
            train = [r for d,records in by_day.items() if d!=day for r in records]
            constrained = [Fraction() for _ in range(4)]
            err = [Fraction() for _ in range(4)]
            for loc,key,event,flag,shifted,previous in test:
                sample = [r for r in train if r[1]==key]
                def hits(v):
                    return sum(r[2]=="earlier" for r in v)
                prior = Fraction(1+hits(sample),len(sample)+2)
                forecast = [prior]
                for idx,act in [(3,flag),(4,shifted),(5,previous)]:
                    selected = [r for r in sample if r[idx]==act]
                    forecast.append((4*prior+hits(selected))/(4+len(selected)))
                for j,value in enumerate(forecast):
                    if key[1]>1:
                        constrained[j] += (value-int(event=="earlier"))**2
                    err[j] += (value-int(event=="earlier"))**2
                print("case",panel,rounded,day,*loc,event,flag,shifted,previous,
                      *(f"{float(v):.8f}" for v in forecast))
            diagnostic.append([q/len(test) for q in constrained])
            print("day",panel,rounded,day,len(test),*(f"{float(q/len(test)):.8f}" for q in err))

        print("structural",panel,rounded,
              *(f"{float(sum(v)/len(v)):.8f}" for v in zip(*diagnostic)))


reconstruct("S01",Path(sys.argv[1]))
reconstruct("S04",Path(sys.argv[2]))
