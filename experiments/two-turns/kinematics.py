"""Bounds without bearing information. Fractions in ms, speeds in m/s."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json

DATA = json.loads(Path(__file__).with_name("readings.json").read_text())
B = range(2)
SIGNS = ("++", "+-", "-+", "--")


def links(exchanged=False, flip1=False, flip3=False):
    # Return local pulse indices [track][episode][site]. Labels follow
    # the witness when the opposite (remote) station is permuted.
    def follow(x):
        end = x if exchanged else 1-x
        return ((x,x ^ flip1), (end ^ flip3,end))
    return [follow(x) for x in B]


def interval(d, v, c, error, ppm):
    # Measured interval = true arrival interval * (1 + clock error)
    # plus signed difference of mark errors. Bound the unknown true
    # interval and then the path-rate effect. No shared-rate assumption
    # between different intervals in this relaxation.
    rho = F(ppm, 1_000_000)
    lower = (max(d)-2*error)/(1+rho)
    upper = (min(d)+2*error)/(1-rho)
    assert 0 < lower and 0 < upper and 0 <= v < c
    if lower > upper:
        return F(1),F(0)
    return lower*c/(c+v),upper*c/(c-v)


def times(x, assoc, site):
    a,b = [DATA[n][site][assoc[x][e][site]]["mark"] for e,n in enumerate(("1","3"))]
    return [F(u-t,16) for u,t in product(b,a)]


def bounds(v, *, c=1500, error=2, ppm=0, gap=50, exchanged=False,
           flip1=False, flip3=False):
    assoc = links(exchanged,flip1,flip3)
    t = []
    for x in B:
        parts = [interval(times(x,assoc,i),v,c,error,ppm) for i in B]
        t.append((max(a for a,b in parts), min(b for a,b in parts)))
    (a,b),(d,e) = t
    # Normally g1+g3. With exchanged labels g1-g3.
    lo,hi = a-e,b-d
    def test(s):
        if a>b or d>e:
            return False
        u=(s[0]=="+")
        w=(s[1]=="+") ^ exchanged
        return (u != w) or (hi>=2*gap if u else lo<=-2*gap)
    return t,(lo,hi),[test(s) for s in SIGNS]


def clock_range(flip1=False,flip3=False, spacing=281, error=2, c=1500):
    # Triangle inequality on each emission with no rate error.
    deltas = []
    for assoc in links(False,flip1,flip3):
        for n,(a,b) in zip(("1","3"),assoc):
            for left,right in product(DATA[n][0][a]["mark"],DATA[n][1][b]["mark"]):
                deltas.append(DATA["epoch"]*1000+F(right-left,16))
    half = F(1000*spacing,c)+2*error
    return max(deltas)-half,min(deltas)+half


def min_speed(kind,**opts):
    def test(micro):
        t,_,signs=bounds(F(micro,1_000_000),**opts)
        return t[kind][0]<=t[kind][1] if isinstance(kind,int) else signs[SIGNS.index(kind)]
    if test(0):
        return "0"
    left,right = 0,100_000_000
    if not test(right):
        return ">100"
    while right-left>1:
        m = (left+right)//2
        if test(m): right=m
        else: left=m
    assert not test(left) and test(right)
    return f"({left/1e6:.6f},{right/1e6:.6f}]"


def tests():
    # Endpoints at the speed limit either way. No error and known T.
    for T,c,v in product((500,1000,40000),(1450,1500),(0,2,4,6,10)):
        for s in (-1,1):
            r = F(T*(c+s*v),c)
            p = interval([r],v,c,0,0)
            assert p[int(s==-1)] == T
    # A moving source cannot create these intervals at two fixed sites.
    assert interval([F(40600)],4,1500,2,0)[0] > interval([F(40000)],4,1500,2,0)[1]
    assert interval([F(100)],0,1500,0,0)==(100,100)
    for u,w in product(B,repeat=2):
        lo,hi=clock_range(u,w)
        assert hi-lo<1000  # even a compatible offset cannot move by a second
    print("Synthetic endpoints, impossible link and clock widths passed")


def show(a):
    return " ".join(f"{float(x):.6f}" for x in a)


if __name__ == "__main__":
    tests()
    for x in B:
        for i in B:
            print("XY"[x],DATA["instruments"][i]["device"],show(times(x,links(),i)))
    print("primary emission intervals in ms, X then Y")
    for t in bounds(4)[0]: print(show(t))
    print("test, v, lower upper (ms), ++ +- -+ --")
    for label,opts in (("main",{}),("c1450",dict(c=1450)),("error5",dict(error=5)),
                       ("ppm50",dict(ppm=50)),("gap0",dict(gap=0)),
                       ("gap15",dict(gap=15)),("gap100",dict(gap=100)),
                       ("AtoA",dict(exchanged=True)),("remote1",dict(flip1=True)),
                       ("remote3",dict(flip3=True)),("both",dict(flip1=True,flip3=True))):
        for v in ([0,2,4,6,10] if label in ("main","AtoA","remote1","remote3","both") else [4]):
            t,p,possible=bounds(v,**opts)
            print(label,v,show(p) if all(l<=h for l,h in t) else "no-link",*map(int,possible))
        print("min speed X Y ++ +- -+ --",*(min_speed(k,**opts) for k in (0,1,*SIGNS)))
    print("possible offset interval from times only (no drift)")
    for a,b in product(B,repeat=2):
        print("swap",a,b,show(clock_range(a,b)))
