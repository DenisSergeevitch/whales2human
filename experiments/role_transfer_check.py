"""T-946. Backward traversal, decimal timing and an independent solver."""
from collections import Counter,defaultdict
from contextlib import redirect_stdout
import csv
from decimal import Decimal as D
from io import StringIO
from math import log
from pathlib import Path
from statistics import median
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import role_transfer as main


def read(file):
    with file.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))


def recount(root):
    rows = dict(enumerate(read(root/"S19A/retag.csv"),2))
    auto = {r["codanum"]:r for r in read(root/"S58B/codasp.csv")}
    hand = {r["codanum"]:r for r in read(root/"S58B/codamd.csv")}
    records,all_gaps = defaultdict(list),defaultdict(list)
    dates = defaultdict(set)
    tag,who,t,end,g,ipi = {},{},{},{},{},{}
    for i,r in rows.items():
        tag[i] = r["Tag"]
        dates[tag[i][:5]].add(r["Date"].replace("מרץ","03").replace("מאי","05"))
        who[i] = int(r["IDN"]) if r["Whale"]=="1" and r["Focal"]=="1.0" and int(r["IDN"]) else -1
        if int(r["Whale"])>=2 and r["Focal"]=="0.0" and not int(r["IDN"]):
            who[i] = -int(r["Whale"])
        n = int(r["nClicks"])
        gs = [D(r.get(f"ICI{k}") or 0).quantize(D(".0000001")) for k in range(1,n)]
        g[i] = gs if 3<=n<=41 and all(v>0 for v in gs) else []
        t[i] = D(r["TsTo"]).quantize(D(".0000001"))
        end[i] = t[i]+sum(gs)
        ipi[i] = [D(r[f"IPI{k}"] or 0) for k in range(1,4)]
        if who[i]>0 and g[i]:
            all_gaps[tag[i][:5],len(g[i])].append(i)
        if "_" in r["REC"]:
            records[tag[i],r["REC"]].append(i)
    assert all(len(d)==1 for d in dates.values())
    assert len(set.union(*dates.values()))==len(dates)
    def rival(i,strict):
        for j in all_gaps[tag[i][:5],len(g[i])]:
            if tag[j]!=tag[i]:
                delta = max(abs(x-y) for x,y in zip(g[i],g[j]))
                if delta<D(".002") or (not strict and delta==D(".002")):
                    return True
        return False
    def known(i):
        return 0<who[i]<9999
    for seq in records.values():
        seq.sort(key=t.get)
        counts = Counter(t[i] for i in seq)
        good = {i for i in seq if g[i] and counts[t[i]]==1}
        for n,b in enumerate(seq):
            if n<1 or b not in good:
                continue
            a = seq[n-1]
            if a not in good or not D(".05") <= t[b]-end[a] <= 30:
                continue

            def controls(role):
                earlier = {-who[j] for j in seq if who[j]<-1 and t[j]<t[a] and -who[j]!=role}
                return [role>2,log(role),log(len(earlier)+1)]
            if known(b) and who[a]<-1 and n>=2:
                p = seq[n-2]
                if not (p in good and who[p]==who[b] and end[p]<t[a]
                        and max(t[b]-t[a],t[a]-t[p])<=30):
                    continue
                if (min(g[p][:2]+g[a][:2]+g[b][:2])<D(".01")
                        or rival(p,True) or rival(b,True)
                        or not all(1<=v<=10 for v in ipi[p]+ipi[a])):
                    continue
                u,v,w = ipi[a]
                level = median(ipi[p])
                cue = sum(min(l,r)<level<max(l,r) for l,r in ((u,v),(v,w)))
                target = (g[p][0]-g[p][-1])*(g[b][0]-g[b][-1])<0
                yield -who[a],main.PULSE,(p,a,b),float(cue),float(target),controls(-who[a])
            if who[b]<-1 and t[b]-end[a]<=10 and known(a) and len(g[a])==4 and not rival(a,False):
                j = n-1
                prev = [i for i in seq[:j] if i in good and who[i]==who[b] and D(".05")<=t[a]-end[i]<=60]
                if not prev:
                    continue
                p = max(prev,key=end.get)
                key = rows[a]["codaNUM2018"]
                if (key not in auto or key not in hand
                        or abs(D(hand[key]["Duration"])-sum(g[a]))>D(".001")
                        or any(r["focal"]!="True" or r["whale"].strip().lower()!=rows[a]["Name"].strip().lower()
                               for r in (auto[key],hand[key]))):
                    continue
                s = auto[key]["autovpkcodastr"]
                if len(s)!=5 or set(s)-set("ai"):
                    continue
                m = hand[key]["handv"]
                rare = min("ai",key=s.count)
                e = [int(x!=y) for x,y in zip(s,s[1:])]
                tests = {
                    main.LABEL[1]:(s[1:4] in ("aia","iai"),log(g[b][1]*g[p][0]/(g[b][0]*g[p][1]))),
                    main.LABEL[2]:(e[3]+e[2]-e[1]-e[0],len(g[b])==2)}
                if m in {"a","i"}:
                    tests[main.LABEL[0]] = (m==rare,log(t[b]-end[a]))
                if s.count(rare)==2:
                    tests[main.LABEL[3]] = (rare*2 in s,min(x-y for x,y in zip(g[b][:2],g[p][:2]))>0)

                for k,(value,outcome) in tests.items():
                    yield -who[b],k,(p,a,b),float(value),float(outcome),controls(-who[b])


def audit(rows,binary,zero):
    # Use the same history matrix. Refit with a separate penalty in raw units.
    X = np.array([r[4]+[r[5]] for r in rows],float)
    y = np.array([r[6] for r in rows],float)
    days = np.array([r[0] for r in rows])
    results = []
    for d in sorted(set(days)):
        m = days!=d
        fits = []
        for q in (X[:,:-1],X):
            u = np.c_[np.ones(len(q)),q]
            s = np.std(q[m],axis=0)
            reg = np.diag(np.r_[0,np.sqrt(10)*np.where(s<1e-12,1,s)])
            fits.append(np.linalg.lstsq(np.vstack([u[m],reg]),np.r_[y[m],np.zeros(len(reg))],rcond=None)[0])
        c = np.mean(y[m]) if binary else median(y[m])
        losses = []
        for i in np.where(~m)[0]:
            def cost(v):
                return (max(0,min(1,v))-y[i])**2 if binary else abs(v-y[i])
            donor = [cost(np.r_[u[i,:-1],u[j,-1]]@fits[1]) for j in np.where(~m)[0] if j!=i]
            losses.append([cost(u[i,:-1]@fits[0]),cost(u[i]@fits[1]),cost(c),np.mean(donor)])
            if zero:
                losses[-1].append(cost(0))
        results.append(np.mean(losses,axis=0))
    return np.array(results)



def run(root):
    by_key = defaultdict(dict)
    for role,k,ids,c,y,v in recount(root):
        assert ids[-1] not in by_key[k]
        by_key[k][ids[-1]] = (role,ids,c,y,v)
    count = 0
    for (panel,k),seq in main.panels(root).items():
        expected = {i:r for i,r in by_key[k].items()
                    if panel=="combined" or (panel=="original")== (r[0]==2)}
        assert len(seq)==len(expected)
        for r in seq:
            role,ids,c,y,v = expected[r[3][-1]]
            if panel!="original":
                assert r[4][-3:]==v
            assert ids==r[3] and role==r[7]
            np.testing.assert_allclose([float(r[5]),r[6]],[c,y],atol=1e-10,rtol=0)
        for disjoint in (False,True):
            use = main.restrict(seq,disjoint)
            used = set()
            keep = []
            for r in sorted(seq,key=lambda r:(*r[:3],r[3][1])):
                if not disjoint or used.isdisjoint(r[3]):
                    keep.append(r)
                    used |= set(r[3])
            freq = Counter(r[0] for r in keep)
            assert use==[r for r in keep if freq[r[0]]>1]
            if len(set(r[0] for r in use))<2:
                continue
            with redirect_stdout(StringIO()):
                costs = main.score(k,use,True)[2]
            alt = audit(use,k in main.BINARY,k in main.ZERO)
            np.testing.assert_allclose(costs,alt,rtol=0,atol=1e-9)
            print(panel,k,disjoint,len(use),costs.size,np.max(np.abs(costs-alt)))
            count += costs.size
    print("total date losses",count)


if __name__=="__main__":
    run(Path(sys.argv[1]))
