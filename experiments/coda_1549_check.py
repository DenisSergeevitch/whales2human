"""T-1549 independent check with a forward scan. Decimal input reader adapted from T-1518."""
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
    def middle(t):
        g = sorted(gaps(t))
        return g[len(g)//2]+g[(len(g)-1)//2]

    for trim in (0,1):
        days = defaultdict(list)
        for rec,items in sorted(by_file.items()):
            history = defaultdict(list)
            seq = sorted(items,key=lambda v:v[2][0])
            scores = []
            for h,(i,role,t) in enumerate(seq):
                if (rec,i) in disputed or not role or len(t)<2 or min(gaps(t))<=0:
                    history.clear()
                    continue
                a = history[role]
                a.append((i,t))
                if h==0 or len(a)<2 or h+1==len(seq):
                    continue
                j,peer,u = seq[h-1]
                k,r,v = seq[h+1]
                b = history[peer]
                if peer==role or len(b)<2 or r!=peer or (rec,k) in disputed:
                    continue
                if len(v)<2 or min(gaps(v))<=0 or not (t[-1]<v[0]<=t[-1]+4*10**9):
                    continue
                ia,x = a[-2]
                ib,y = b[-2]
                if (u[-1]>=t[0] or x[-1]>=t[0] or y[-1]>=u[0]
                        or t[0]-min(x[0],y[0])>30*10**9):
                    continue
                left,right = middle(t)-middle(x),middle(u)-middle(y)
                if not (left and right):
                    continue
                z = u[1]-u[0]
                delta = v[1]-v[0]-z
                if trim and not (10**8<=z<=5*10**8):
                    continue
                key = (int(right>0),z>2*10**8,middle(t)+middle(u)>8*10**8,
                       t[0]-y[0]>5*10**9)
                scores.append(((rec,ia,ib,j,i,k),key,int(delta>0),int(delta==0),int(left>0)))
            for q,row in enumerate(scores):
                days[rec[:5]].append(row+(scores[(q+1)%len(scores)][4],))

        for d,items in sorted(days.items()):
            others = [row for key,g in days.items() if key!=d for row in g]
            risk = [Fraction() for _ in range(4)]
            for loc,key,outcome,tie,a,other in items:
                near = [r for r in others if r[1]==key]
                p = Fraction(1+sum(r[2] for r in near),2+len(near))
                result = [p]
                for col,flag in [(4,a),(5,other)]:
                    sub = [r[2] for r in near if r[col]==flag]
                    result.append((sum(sub)+4*p)/(4+len(sub)))
                result.append(Fraction(1-key[0]))
                for i,r in enumerate(result):
                    risk[i] += (r-outcome)**2
                print("case",panel,trim,d,*loc,key[0],a,other,outcome,tie,
                      *(f"{float(v):.8f}" for v in result))
            print("day",panel,trim,d,len(items),*(f"{float(v/len(items)):.8f}" for v in risk))


reconstruct("S01",Path(sys.argv[1]))
reconstruct("S04",Path(sys.argv[2]))
