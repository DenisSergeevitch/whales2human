"""Within-bout role changes. Run from worktree root."""
import sys
from pathlib import Path
from collections import defaultdict, Counter
from itertools import pairwise
from statistics import mean

sys.path.insert(0,str(Path(__file__).resolve().parent))
import partner_switch as p

root=Path(sys.argv[1])
p.RETAG="Assayag/roles.csv"
p.META="S58B/codamd.csv"
p.HASH[p.RETAG]=p.HASH["dswp-2014-2016-retagged-maor-2025.csv"]
p.HASH[p.META]=p.HASH["codamd.csv"]
p.HASH["S58B/codasp.csv"]="770af6f8057d6b88ccbf18b815015955795cbd7b20ae65733153d28cf117cb5b"
R=dict(p.rows(root,p.RETAG))
p.DEV={r["Tag"][2:]:r["Tag"][2:5] for r in R.values()}
recs=p.load(root,False)
for day in sorted(set(p.DEV.values())):
    p.credit(day,[x for (d,_),v in recs.items() if d==day for x in v])


def index(f):
    v=list(p.rows(root,f))
    m={r["codanum"]:r for _,r in v}
    assert len(v)==len(m)
    return m


def end(x):
    return x.t+(sum(x.gaps) if x.complete else p.ns(R[x.row]["Duration"]))


M=index(p.META)
P=index("S58B/codasp.csv")
for auto in (False,True):
    G=defaultdict(list)
    N=Counter()
    for (day,rec),v in recs.items():
        for a,b in pairwise(sorted(v,key=lambda x:x.t)):
            s,r=R[a.row],R[b.row]
            if a.role<=1 or b.role!=1 or s["Bout"]!=r["Bout"]:
                continue
            N["adj"]+=1
            if s["Focal"]!="0.0" or not all(x.complete and x.gaps and min(x.gaps)>0 for x in (a,b)):
                continue
            if not 50*p.MS<=b.t-end(a)<=10*p.S:
                continue
            if any(x not in (a,b) and x.t<=end(b) and end(x)>=a.t for x in v):
                continue
            N["clean"]+=1
            if not b.name or b.disputed:
                continue
            j=r["codaNUM2018"]
            m=M[j]
            if m["codatype"]!=r["guy_coda_type"] or abs(p.ns(m["Duration"])-sum(b.gaps))>p.MS:
                continue
            y=P.get(j,{}).get("autovbycoda") if auto else m["handv"]
            if y in ("a","i"):
                G[b.name,rec,r["Bout"],m["codatype"]].append((a,b,y))
                N["eligible"]+=1
                N["named"]+=bool(a.sender)
    daily=defaultdict(list)
    for k,g in G.items():
        z=[[],[]]
        for (a,b,y),(c,d,w) in pairwise(g):
            if d.t-b.t>180*p.S:
                continue
            i=int(a.role!=c.role)
            z[i].append(int(y!=w))
            N[i]+=1
            N[i,"change"]+=y!=w
            if a.sender and c.sender:
                N["named",a.sender!=c.sender]+=1
            if "--details" in sys.argv:
                print(k,b.row,d.row,a.role,c.role,y,w)
        if all(z):
            print(k,len(g),z)
            daily[k[1][2:5]].append(mean(z[1])-mean(z[0]))
    print('auto',auto,len(G),N)
    print({k:mean(v) for k,v in daily.items()},mean(map(mean,daily.values())) if daily else None)
