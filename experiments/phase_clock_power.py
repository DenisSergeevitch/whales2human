"""Can the two observed clocks distinguish a specified timing tilt? CPython 3.13."""
from fractions import Fraction as F
from math import ceil, cos, factorial, floor, tau
from pathlib import Path
import json
import runpy
import sys

S = 10**9
H = 6*S
UNIT = 10**13
PI = F(3141592653589793,10**15)


def cosine(n,d):
    """Integer approximation to UNIT*cos(2*pi*n/d) with error below 2 units."""
    n = n%d
    x = 2*PI*F(min(n,d-n),d)
    t = v = F(1)
    for k in range(1,15):
        t = -t*x*x/((2*k-1)*(2*k))
        v += t
    # pi error < 1e-15, Taylor remainder <= pi^30/30!, floor < 1 unit.
    return floor(UNIT*v)


def interval(k,p,q,age):
    # Times in units of a quarter nanosecond. Include both endpoints to
    # upper bound the range in the open-left original interval.
    last = 4*(H-k*p)
    first = (q-4*age-2*k*p)%(2*q)
    points = [0,last,*range(first,last+1,2*q)]
    vals = [cosine(t+4*(age+k*p),4*q)-cosine(t+4*age,4*q) for t in points]
    return (max(-2*UNIT,min(vals)-4),min(2*UNIT,max(vals)+4))


def envelope(keep,other,age):
    p,q,a = (round(v*S) for v in (keep,other,age))
    assert 15*S//10<=min(p,q)<=max(p,q)<=8*S
    idx = range(1,(H-1)//p+1)
    if not idx:
        return (F(0),)*4
    box = {k:interval(k,p,q,a) for k in idx}
    # Find the smallest R with a common point c in all intervals
    # [(upper_k - R)/k, (lower_k + R)/k].
    best = max(F(j*box[k][1]-k*box[j][0],(k+j)*UNIT) for k in idx for j in idx)
    naive = F(max(abs(z) for pair in box.values() for z in pair),UNIT)
    # cos(2*pi*(1/4 - kP/(2Q))) equals sin(pi*kP/Q).
    ratio = max(F(2*(abs(cosine(q-2*k*p,4*q))+2), UNIT) for k in idx)
    ratio = min(F(2),ratio)
    if p%q==0:
        ratio = F(0)
    assert 0<=best<=naive and best<=ratio+F(10,UNIT)
    # A calculation with only the periods and the bound pi < 22/7.
    simple = max(min(F(2), F(44*min(k*p%q,(-k*p)%q),7*q)) for k in idx)
    return min(best,ratio),min(naive,ratio),ratio,simple


def log_lower(x):
    """Lower bound for log(x) via 2 atanh((x-1)/(x+1))."""
    z = (x-1)/(x+1)
    n = 48
    partial = 2*sum(z**(2*i+1)/(2*i+1) for i in range(n))
    tail = 2*abs(z)**(2*n+1)/((2*n+1)*(1-z*z))
    return partial-tail


def information_lower(q):
    """Necessary nats for power q at size 1/20."""
    return q*log_lower(20*q)+(1-q)*log_lower((1-q)*F(20,19))


def power_cap(limit):
    """Return a certified ceiling, rounded up to tenths of a percent."""
    low,high = 50,1000
    while low+1<high:
        mid = (low+high)//2
        if information_lower(F(mid,1000))>limit:
            high = mid
        else:
            low = mid
    return high


def report(rows, toward, extra):
    def clocks(r):
        if toward=="B":
            return r.a_period,r.period,r.age
        return r.period,r.a_period,r.a_age

    bounds = [envelope(*clocks(r)) for r in rows]
    assert all(min(clocks(r)[:2])>=3 for r in rows)
    out = dict(toward=toward,issues=len(rows),
               multi=sum(clocks(r)[0]<6 for r in rows))
    for key,col in zip(("fixed","zero_slope","any_phase","simple"),zip(*bounds),strict=True):
        total = sum(v*v for v in col)/32
        assert type(total) is F
        out[key] = dict(nats_up=ceil(total*10**6)/10**6,
                        power_per_thousand=power_cap(total))
    # Post hoc sensitivity. Maximize separately by date over recorder choices.
    totals = {}
    for r in rows+extra:
        simple = envelope(*clocks(r))[-1]
        totals[r.day] = totals.get(r.day,F(0))+simple**2/32
    dates = {d[:3] for d in totals}
    total = sum(max(v for d,v in totals.items() if d[:3]==day) for day in dates)
    out["max_one_view_simple"] = ceil(total*10**6)/10**6
    return out


def test():
    # Bound pi via the alternate partial sums in Machin's identity.
    def lower(q):
        return sum(F((-1)**k,q**(2*k+1)*(2*k+1)) for k in range(14))
    def upper(q):
        return lower(q)+F(1,29*q**29)
    assert PI<16*lower(5)-4*upper(239)<16*upper(5)-4*lower(239)<PI+F(1,10**15)
    assert (F(22,7)**30/factorial(30)+F(1,10**15))*UNIT<1
    assert envelope(2.,2.,.4)==(0,0,0,0)
    assert envelope(6.,4.,.4)==(0,0,0,0)
    for p,q,a in [(1.51,3.8,1.),(1.7,1.52,.1),(2.53,7.99,.65),(5.84,2.1,.8)]:
        for k in range(1,int(6/p)+1):
            lo,hi = interval(k,round(p*S),round(q*S),round(a*S))
            for j in range(1001):
                t = (6-k*p)*j/1000+a
                d = cos(tau*(t+k*p)/q)-cos(tau*t/q)
                assert lo/UNIT<=d<=hi/UNIT
    assert information_lower(F(4,5))>F(190644,100000)
    assert power_cap(F(1,2))<400 and power_cap(F(5))==1000
    print("Cosine, envelope and divergence checks passed")


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Require assertions and --test or DATA")
    if sys.argv[1]=="--test":
        test()
    else:
        folder = Path(__file__).parent
        census = runpy.run_path(str(folder/"phase_clock_roster.py"))["census"]
        for mode in ("all","spaced","delay"):
            rows,_ = census(Path(sys.argv[1]),mode)
            extra,_ = census(Path(sys.argv[1]),mode,alternates=True)
            for direction in ("B","A"):
                print(json.dumps(dict(mode=mode,**report(rows,direction,extra))))
