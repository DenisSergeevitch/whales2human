"""T-1251. Relative type use, stricter opposition and identity coverage."""
from collections import Counter, defaultdict
import csv
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from random import Random
from statistics import mean
import sys

S01 = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def read(file, pin):
    if sha256(file.read_bytes()).hexdigest()!=pin:
        raise ValueError("Check input release")
    with file.open(encoding="utf-8-sig", newline="") as source:
        for r in csv.DictReader(source):
            d = r["Date"].replace("מרץ","03").replace("מאי","05").replace("-","/")
            r["day"] = datetime.strptime(d,"%d/%m/%Y").date()
            yield r


def named(i):
    return i.isdigit() and i not in {"0","9999","59871"}


def raw_pairs(rows, key):
    names = defaultdict(set)
    for r in rows:
        if named(r["IDN"]):
            names[r["Unit"],r["day"]].add(r["IDN"])
    pairs = Counter((u,a,b) for (u,d),h in names.items() for a,b in combinations(sorted(h),2))
    print("source",key,len(rows),len({r["day"] for r in rows}),len(pairs),
          sum(c>=2 for c in pairs.values()),max(pairs.values(),default=0))


def groups(rows, key):
    seen = defaultdict(list)
    cells = defaultdict(lambda:defaultdict(list))
    kept = missing = copies = 0
    for r in rows:
        n,d,u,t = int(r['nClicks']),r["day"],r['Unit'],r['CodaType']
        if n not in range(3,11) or {u,t}&{'','NA','#N/A','UNK','unclassified'} or 'NOISE' in t:
            continue
        g = [round(float(r[f'ICI{i}'])*1e9) for i in range(1,n)]
        if min(g)<=0:
            continue
        if any(all(abs(x-y)<2000000 for x,y in zip(g,h)) for h in seen[n,d]):
            copies += 1
            continue
        seen[n,d].append(g)
        kept += 1
        if not named(r["IDN"]):
            missing += 1
            continue
        cells[u,d,n][r['IDN']].append(t)
    print("rows",key,kept,missing,copies)
    return dict(cells)


def eligible(cells):
    days = defaultdict(set)
    for (u,d,n),h in cells.items():
        days[u,d].update(h)
    dates = defaultdict(list)
    for (u,d),who in sorted(days.items()):
        for a,b in combinations(sorted(who),2):
            dates[u,a,b].append(d)
    print("common",len(dates),sum(len(x)>1 for x in dates.values()))
    return [(*k,ds[0],ds[-1]) for k,ds in sorted(dates.items()) if len(ds)>1]


def draw(cells, rng=None):
    props = {}
    for k,h in cells.items():
        labels = sum(h.values(),[])
        if rng is not None:
            rng.shuffle(labels)
        for i,v in h.items():
            props[k,i] = Counter(labels[:len(v)])
            labels = labels[len(v):]
    return props


def diff(a,b,t,s,exact):
    if exact:
        return Fraction(a[t]-a[s],a.total())-Fraction(b[t]-b[s],b.total())
    return a[t]/a.total()-a[s]/a.total()-b[t]/b.total()+b[s]/b.total()


def select(props,u,a,b,d,exact):
    best = None
    for n in range(3,11):
        A,B = [props.get(((u,d,n),i)) for i in (a,b)]
        if not A or not B:
            continue
        for t,s in combinations(sorted(A.keys()|B.keys()),2):
            z = diff(A,B,t,s,exact)
            if z:
                best = max(best or (0,), (abs(z),n,t,s,z))
    return best


def survives(C,D,t,s,first):
    for i,counts in enumerate([C,D]):
        if counts.total()==1:
            return False
        for label in counts:
            cases = [C.copy(),D.copy()]
            cases[i][label] -= 1
            if diff(*cases,t,s,True)*first<=0:
                return False
    return True


def score(props, pairs, later=None, exact=True):
    result = []
    for u,a,b,d,e in pairs:
        best = select(props,u,a,b,d,exact)
        if best is None:
            continue
        _,n,t,s,first = best
        C,D = [props.get(((u,e,n),i)) for i in (a,b)]
        if not C or not D:
            continue
        value = diff(C,D,t,s,exact)*first
        points = 2 if value>0 else 1 if value==0 else 0
        if later is None:
            result.append(points/2)
            continue
        A,B = [props[(u,d,n),i] for i in (a,b)]
        sample = [v.total() for v in [A,B,C,D]]
        robust = int(points==2 and survives(C,D,t,s,first))
        x,y,z,w = (v[t]-v[s] for v in [A,B,C,D])
        opposite = int(x*y<0 and x*z>0 and y*w>0)
        print("counts",u,a,b,*[(v[t],v[s]) for v in [A,B,C,D]])
        print("pair",u,a,b,d,e,n,t,s,*sample,points,robust,opposite)
        result.append((u,a,b,points/2,min(sample),robust,opposite))
        for day in sorted({k[1] for k,i in later if k[0]==u and i==a}):
            P,Q = [later.get(((u,day,n),i)) for i in (a,b)]
            if P and Q:
                out = diff(P,Q,t,s,exact)*first
                print("later",u,a,b,day,n,t,s,P.total(),Q.total(),(out>0)-(out<0),
                      P[t],P[s],Q[t],Q[s])
    return result


def main(path,retag):
    source = list(read(path,S01))
    early = [r for r in source if int(r['codaNUM2018'])<=4930]
    late = [r for r in source if int(r['codaNUM2018'])>4930]
    other = list(read(retag,S19A))
    for label,rows in [('historical',early),('later',late),('retagged',other)]:
        raw_pairs(rows,label)
    print("retagged_ID_by_focal",dict(Counter(r["Focal"] for r in other if named(r['IDN']))))
    print("later_overlap_days",len({r['day'] for r in late}&{r['day'] for r in other}))
    old = groups(early,"historical")
    new = groups(late,"later")
    pairs = eligible(old)
    eligible(new)
    results = score(draw(old),pairs,draw(new))
    print("summary",len(results),sum(z[3] for z in results))
    for u in sorted({z[0] for z in results}|{"all"}):
        group = [z for z in results if u=="all" or z[0]==u]
        enough = [z for z in group if z[4]>=3]
        print("tests",u,len(group),len(enough),sum(z[3] for z in enough),
              sum(z[5] for z in group),sum(z[6] for z in group))
    for which,idx in [('identity',slice(1,3)),('unit',slice(0,1))]:
        omission = [mean(z[3] for z in results if x not in z[idx])
                    for x in sorted({i for z in results for i in z[idx]})]
        print("omission",which,len(omission),min(omission),max(omission))
    for order,groups_in_order in [("pilot",dict(sorted(old.items(),key=lambda item:item[0][1]))),
                                  ("file",old)]:
        rng = Random(1218)
        prior,exact = [],[]
        target = mean(z[3] for z in results)
        for j in range(1,1000):
            same = draw(groups_in_order,rng)
            prior.append(mean(score(same,pairs,exact=False)))
            exact.append(mean(score(same,pairs)))
            if (prior[-1]>=target)!=(exact[-1]>=target):
                print("crossing",order,j,prior[-1],exact[-1])
        for method,null in [("float",prior),("fraction",exact)]:
            print("permuted",order,method,len(null),mean(null),
                  sum(s>=target for s in null))
        print("changed",order,sum(x!=y for x,y in zip(prior,exact)))


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
