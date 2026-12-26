"""Post hoc maximum visible weight by direct endpoint enumeration.

Rebuild observations with check.py rather than loading the original trials.
"""
from collections import defaultdict
from datetime import datetime, timezone
from fractions import Fraction as Q
from pathlib import Path
from runpy import run_path
import sys

api = run_path(str(Path(__file__).with_name("check.py")))
period = api["PERIOD"]
avg = api["mean"]


def possible(group,limits):
    lo,hi = limits
    points = [lo,hi]
    for x,y,weight,real in group:
        points.extend(lo+(v-lo)%period for v in (x,y))
    def value(t):
        out = Q(0)
        for x,y,weight,real in group:
            if (t-x)%period<=y-x:
                out += weight
            elif real:
                return None
        return out
    options = [value(t) for t in points if t<=hi]
    return max(v for v in options if v is not None)


def estimates(selection,trials,pairs,times,zones):
    by_day = defaultdict(lambda:defaultdict(list))
    for (tag,a,b,i,j,r),(side,h,k,matched) in trials.items():
        if tag!=selection or not matched:
            continue
        stamp = times[a]-20*3600
        day = datetime.fromtimestamp(stamp,tz=timezone.utc).date().isoformat()
        by_day[day][a,b,i,j].append((r,side,bool(h),bool(k)))
    print(selection,"night or omission, double, any, half count (close, wide), ceiling, residual")
    daily = {}
    for d,ev in sorted(by_day.items()):
        terms = []
        bundles = defaultdict(list)
        for (a,b,i,j),seen in ev.items():
            n = sum(side=="C" for r,side,h,k in seen)
            weight = Q(1,n*len(ev))
            t = times[a]
            guard = api["BAND"][selection][-1]+15
            for r,side,h,k in seen:
                if side=="C":
                    p,q = pairs[a,b,i,j,r][:2]
                    off = api["minute"](t)
                    bundles[t//600,r].append((off+min(p,q)-guard,off+max(p,q)+guard,weight,h and k))
            terms.append([avg([Q(f(h,k)) for r,side,h,k in seen if side==arm])
                          for f in [min,max,lambda h,k:Q(h+k,2)] for arm in "CW"])
        # A single file key can never cross nights in this design.
        cap = sum(possible(group,zones[key]) for key,group in bundles.items())
        mu = [avg(list(x)) for x in zip(*terms)]
        assert mu[0]<=cap<=1
        daily[d] = mu+[cap,mu[1]-cap]
        print(d,*daily[d])
    for omit in [None,*sorted(daily)]:
        use = [v for d,v in daily.items() if d!=omit]
        v = [avg(list(c)) for c in zip(*use)]
        print("omit",omit,*v)
        print("rounded",*(round(float(x),9) for x in v))


def main(root):
    observations,groups,times,local,remote = api["inputs"](root)
    _,zones = api["restrictions"](observations)
    proj,pairs = api["comparisons"](groups,times,local,remote)
    trials,_,_ = api["tests"](pairs,proj,times,zones)
    for subset in ["M","S"]:
        estimates(subset,trials,pairs,times,zones)


if __name__=="__main__":
    main(Path(sys.argv[1]))
