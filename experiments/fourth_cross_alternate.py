"""T-887 and T-894. Additional views on the same dates, with whole dates withheld."""
from collections import Counter,defaultdict
from pathlib import Path
from math import log
from statistics import fmean
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import fourth_cross as old
import fourth_cross_check as check


def alternatives(dates, strict):
    out = []
    for d, calls in sorted(dates.items()):
        if d in old.MAY:
            continue
        sizes = Counter(v.tag for v in calls if v.role==1 and v.identity!=9999
                        and v.gaps and "_" in v.rec)
        tags = sorted({v.tag for v in calls})
        winner = max(tags,key=lambda t:sizes[t])
        for tag in tags:
            if tag==winner:
                continue
            local = [v for v in calls if v.tag==tag]
            for row in old.extract({d:local}):
                tri = [c for c in local if c.row in row.rows]
                if any(c.tag!=v.tag and c.gaps and len(v.gaps)==len(c.gaps)
                       and (strict or c.role==v.role==1)
                       and max(abs(x-y) for x,y in zip(c.gaps,v.gaps))<20000
                       for c in tri for v in calls):
                    continue
                out.append(row)
    return out


def recount(days,strict):
    result = set()
    for day,rows in days.items():
        if day.year==2018:
            continue
        names = {r["tag"] for r in rows}
        def rank(t):
            return (-sum(1 for r in rows if r["tag"]==t and r["wearer"]
                      and r["animal"]!=9999 and r["g"] and "_" in r["rec"]),t)
        for t in names-{min(names,key=rank)}:
            for _,loc,*_ in check.triples(day,[r for r in rows if r["tag"]==t]):
                tri = [r for r in rows if r["row"] in loc[1:]]
                if any(v["tag"]!=t and (strict or (v["wearer"] and r["wearer"]))
                       and len(r["g"])==len(v["g"]) and
                       all(abs(a-b)*500<10**7 for a,b in zip(v["g"],r["g"]))
                       for v in rows for r in tri):
                    continue
                result.add(tuple(loc[1:]))
    return result


def event(g,p,rule):
    if rule=="median":
        return int(g[2]>sorted(p)[1])
    return int(g[2]>max(g[:2]))


def design(t,lookup,rule):
    p,a,b = (lookup[k].gaps[:3] for k in t.rows)
    if rule=="median":
        x = t.base+t.extra
        assert event(b,p,rule)==t.target
    else:
        lo,hi = min(p),max(p)
        x = t.base+[log(a[0]/1e7),log(a[1]/1e7),log(hi/lo),
                    log(a[1]/a[0]),log(b[1]/b[0])]
        x.extend(int(lo<=g<=hi) for g in (*a[:2],*b[:2]))
    return (t,x+[event(a,p,rule)],event(b,p,rule),p,a)


def evaluate(training,testing,lookup,rule,mode):
    rows = [design(t,lookup,rule) for t in training]
    tests = [design(t,lookup,rule) for t in testing]
    y = np.array([t[2] for t in rows])
    x = np.array([t[1] for t in rows])
    losses = []
    for day in sorted({t.day for t in testing}):
        group = [t for t in tests if t[0].day==day]
        mask = np.array([r[0].day!=day for r in rows])
        fit = [r for r,keep in zip(rows,mask) if keep]
        base,_ = old.fit(x[:,:-1],y,mask)
        added,_ = old.fit(x,y,mask)
        simple,_ = check.regression(fit,False)
        extra,_ = check.regression(fit,True)
        rates = []
        for t,z,target,p,a in group:
            v = z[:-1]
            substitutes = [event(other[4],p,rule) for other in group if other[0]!=t]
            preds = np.clip([base(v),added(z)]+[added(v+[b]) for b in substitutes],0,1)
            np.testing.assert_allclose(preds,[simple(v),extra(z)]+[extra(v+[b]) for b in substitutes],
                                       atol=1e-10,rtol=0)
            sq = (preds-target)**2
            alt = fmean(sq[2:]) if substitutes else np.nan
            vals = [sq[0],sq[1],(y[mask].mean()-target)**2,alt]
            rates.append(vals)
            print("case",mode,rule,day,t.rec,*t.rows,z[-1],target,
                  int(any(u!=z[-1] for u in substitutes)),*np.round(vals,8))
        losses.append(np.mean(rates,axis=0))
        print("day",mode,rule,day,len(rates),sum(t[2] for t in group),*np.round(losses[-1],8))
    if not losses:
        print(mode,rule,"no test data")
        return
    scores=np.array(losses)
    print("overall",mode,rule,len(testing),len(scores),sum(r[2] for r in tests),
          *np.round(scores[:,:3].mean(0),9))
    gain=scores[:,0]-scores[:,1]
    if len(gain)>1:
        omit=(sum(gain)-gain)/(len(gain)-1)
        rng=np.random.default_rng(40887)
        draws=rng.choice(gain,size=(9999,len(gain))).mean(axis=1)
        print("gain",*np.round([gain.mean(),*np.quantile(draws,[.025,.975]),min(omit),max(omit)],8))
    ok=np.isfinite(scores[:,-1])
    if any(ok):
        print("donor days",sum(ok),*np.round(scores[ok].mean(0),9))


def main(a,d):
    data=old.read(a,d)
    earlier={day:calls for day,calls in data.items() if day not in old.MAY}
    lookup={c.row:c for seq in earlier.values() for c in seq}
    primary=old.subset(old.extract(earlier),False)
    assert len(primary)==72
    other=check.records(a,d)
    for strict in (False,True):
        alternate=alternatives(earlier,strict)
        assert {t.rows for t in alternate}==recount(other,strict)
        dates=Counter(t.day for t in alternate)
        panels={"no-copy":alternate} if strict else {
            "all":alternate,"multiple":[t for t in alternate if dates[t.day]>1]}
        for mode,tests in panels.items():
            for rule in ("median","maximum"):
                evaluate(primary,tests,lookup,rule,mode)


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
