"""Second eligibility and score calculation. Share checked parsing and history design."""
from collections import Counter,defaultdict
import contextlib
from io import StringIO
from math import log
from pathlib import Path
from statistics import median
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import role_neighbours as primary


def opportunities(rows):
    sec = 10**7
    records = defaultdict(list)
    freq = Counter()
    for r in rows:
        if "_" in r["REC"]:
            records[r["Tag"],r["REC"]].append(r)
            if r["wearer"] and r["id"]!=9999 and r["g"]:
                freq[r["Tag"]]+=1
    chosen = min((r["Tag"] for r in rows),key=lambda k:(-freq[k],k))
    def clean(r,strict):
        if not r["wearer"]:
            return True
        for q in rows:
            if (r["Tag"]!=q["Tag"] and q["wearer"] and len(r["g"])==len(q["g"])):
                delta = max(abs(x-y) for x,y in zip(r["g"],q["g"]))
                if delta<20000 or (strict and delta==20000):
                    return False
        return True
    def own(r):
        return r["wearer"] and r["id"]!=9999
    for (tag,rec),group in sorted(records.items()):
        seq = sorted(group,key=lambda r:(r["start"],r["row"]))
        counts = Counter(r["start"] for r in seq)
        def good(r):
            return r["g"] and counts[r["start"]]==1
        for j,b in enumerate(seq):
            if j<2 or not good(b):
                continue
            p,a = seq[j-2:j]
            t = a["start"]
            wait = b["start"]-t-sum(a["g"])
            if not good(a) or wait<500000:
                continue
            g,h = a["g"],b["g"]
            if own(a) and b["other"] and a["code"] and len(g)==4 and wait<=10*sec and clean(a,True):
                prev = [(t-r["start"]-sum(r["g"]),i,r) for i,r in enumerate(seq[:j])
                        if r["other"] and good(r)]
                matches = [item for item in prev if 500000<=item[0]<=60*sec]
                if not matches:
                    continue
                last = min(matches)[2]
                v = last["g"]
                ids = (last["row"],a["row"],b["row"])
                s,m = a["code"]
                if m in ("a","i"):
                    yield "majority-delay",ids,int(Counter(s).most_common()[0][0]!=m),log(wait/sec)
                yield "isolate-slow",ids,int(s[1:4] in ("iai","aia")),log(h[1]*v[0]/(v[1]*h[0]))
                diff = np.diff([int(k=='a') for k in s])!=0
                yield "front-vs-tail",ids,int(sum(diff[2:])-sum(diff[:2])),int(len(h)==2)
                (token,n) = Counter(s).most_common()[-1]
                if n==2:
                    yield "minority-double",ids,int(token*2 in s),int(min(h[0]-v[0],h[1]-v[1])>0)
            if not (own(b) and own(p) and good(p) and p["id"]==b["id"] and a["other"]):
                continue
            z = p["g"]
            if (t-p["start"]<=sum(z) or max(t-p["start"],b["start"]-t)>30*sec or
                    min(z[:2]+g[:2]+h[:2])<100000 or not all(clean(r,False) for r in (b,p))):
                continue
            ids = (p["row"],a["row"],b["row"])
            ipi = p["ipi"]+a["ipi"]
            if min(ipi)>=1 and max(ipi)<=10:
                pivot = median(ipi[:3])
                cue = sum(min(x,y)<pivot<max(x,y) for x,y in zip(ipi[3:],ipi[4:]))
                answer = (z[0]<z[-1] and h[0]>h[-1]) or (z[0]>z[-1] and h[0]<h[-1])
                yield "pulse-crossing-rank",ids,cue,int(answer)
            if tag==chosen and min(map(len,(z,g,h)))>=3 and min(z[2],g[2],h[2])>=100000:
                yield "third-echo",ids,int(g[2]>max(g[:2])),int(h[2]>max(h[:2]))
                yield "fourth-cross",ids,int(g[2]>median(z[:3])),int(h[2]>median(z[:3]))


def validate(k,group):
    selected = [t for t in group if t.unit]
    counts = Counter(t.day for t in selected)
    data = [t for t in selected if counts[t.day]>1]
    day,identity,unit,x,cue,y = [np.asarray([getattr(t,key) for t in data])
                                 for key in ("day","identity","unit","x","cue","y")]
    continuous = k in ("isolate-slow","majority-delay")
    for d in sorted(set(day)):
        mask = day==d
        train = ~mask & ~np.isin(identity,identity[mask]) & ~np.isin(unit,unit[mask])
        if sum(train)<10 or any(len(set(v[train]))<=1 for v in (cue,y,day)):
            continue

        def model(u):
            z = u[train]
            sd = z.std(0)
            sd[sd<1e-12]=1
            basis = (z-z.mean(0))/sd
            m = y[train].mean()
            weights = basis.T@np.linalg.solve(10*np.eye(len(z))+basis@basis.T,y[train]-m)
            return m+((u-z.mean(0))/sd)@weights,weights[-1],weights[-1]/sd[-1]

        history = model(x)[0]
        pred,slope,coef = model(np.column_stack((x,cue)))
        pairs = defaultdict(list)
        indices = sorted(np.flatnonzero(mask),key=lambda i:data[i].locator)
        for a,i in enumerate(indices):
            for j in indices[a+1:]:
                if cue[i]==cue[j]:
                    continue
                r,s = data[i],data[j]
                key = (i,j)
                pairs['day'].append(key)
                if r.rec==s.rec and r.identity==s.identity:
                    pairs['record'].append(key)
                    if abs(r.onset-s.onset)<=600000000:
                        pairs['minute'].append(key)
                        if len(set(r.locator+s.locator))==6:
                            pairs['distinct'].append(key)
        available = set(i for j in indices for i in data[j].locator)
        edges = sorted(pairs.get('distinct',[]),key=lambda p:abs(data[p[0]].onset-data[p[1]].onset))
        for i,j in edges:
            rows = set(data[i].locator+data[j].locator)
            if rows<=available:
                pairs['matching'].append((i,j))
                available -= rows
        for panel,edges in pairs.items():
            errors = []
            for i,j in edges:
                for a,b in ((i,j),(j,i)):
                    swap = pred[a]+coef*(cue[b]-cue[a])
                    p = np.array([history[a],pred[a],swap])
                    errors.append(abs(p-y[a]) if continuous else (p.clip(0,1)-y[a])**2)
            seen = {i for edge in edges for i in edge}
            yield (panel,d),[len(edges),len(seen),sum(y[i]!=y[j] for i,j in edges),
                             len({data[i].rec for i in seen}),
                             len({j for i in seen for j in data[i].locator}),
                             *np.mean(errors,0),slope]


if __name__=="__main__":
    days = primary.load(*map(Path,sys.argv[1:]))
    alt = defaultdict(list)
    for day in sorted(days):
        for task,ids,c,y in opportunities(days[day]):
            alt[task].append((ids,c,y))
    pools = primary.assemble(days)
    assert alt.keys()==pools.keys()
    for k,group in pools.items():
        assert [item[0] for item in alt[k]]==[t.locator for t in group]
        np.testing.assert_allclose([a[1:] for a in alt[k]],[(t.cue,t.y) for t in group],rtol=0,atol=1e-12)
        control = dict(validate(k,group))
        raw = StringIO()
        with contextlib.redirect_stdout(raw):
            primary.evaluate(k,group)
        first = {(v[2],v[3]):np.array(v[4:],float) for line in raw.getvalue().splitlines()
                 if (v:=line.split())[0]=="date"}
        assert control.keys()==first.keys()
        error = max(np.max(abs(control[d]-first[d])) for d in first)
        assert error<1e-9
        print("checked",k,len(group),len(first),error)
