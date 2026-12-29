"""Post hoc checks and a reusable response calculation for rectangular delays."""
from argparse import ArgumentParser
from decimal import Decimal
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import score as s


def response_weights(x,w):
    """Return q so the coefficient of column zero on any outcome y equals q@y."""
    residual = x[:,0]-x[:,1:]@s.solve(x[:,1:],x[:,0],w)
    return w*residual/(residual@(w*residual))


def overlap(a,b,c,d):
    return max(0,min(b,d)-max(a,c))


def episode(panel,begin,end):
    """Effect on Y of a unit loss on [begin,end) seconds after every slow tick."""
    lo,hi = round(begin*s.S),round(end*s.S)
    def delta(t,a,b):
        return -sum(overlap(a,b,x+lo,x+hi) for x in t.bout[-1])/s.S
    return s.effects(np.array([[delta(t,a,b) for a,b in s.windows(t)] for t in panel]))[2]


def test(panel,lists):
    X = np.array([t.design() for t in panel])
    w = s.weights(panel)
    q = response_weights(X,w)
    Y = s.effects(s.counts(panel,lists))[2]
    assert np.allclose(q@X,[1,0,0])
    revised = X.copy()
    for i,t in enumerate(panel):
        windows = s.windows(t)
        def carry(a,b):
            return sum(overlap(a,b,p+2*s.S,p+4*s.S) for p in t.bout[-1][:t.j-1])/s.S
        revised[i,1]+=carry(*windows[3])-carry(*windows[2])
    exact = s.solve(revised,episode(panel,2,4),w)
    assert np.allclose(exact,[1,1,0])
    print("revised lag-2 response",*(f"{v:+.6f}" for v in exact))
    print("observed original and revised",f"{q@Y:+.6f}",f"{s.solve(revised,Y,w)[0]:+.6f}")
    for lo,hi in [(0,.25),(0,.5),(0,1),(1,5),(2,5)]:
        print(f"{lo} to {hi} s: {q@episode(panel,lo,hi):+.8f}")
    early,late = episode(panel,1,3),episode(panel,3,5)
    a,b = q@early,q@late
    if a*b<0:
        share = b/(b-a)
        net = q@(share*early+(1-share)*late)
        print(f"early weight={share:.8f} late weight={1-share:.8f} net={net:+.10f}")


def alternatives(panel,lists,name):
    X = np.array([t.design() for t in panel])
    Y = s.effects(s.counts(panel,lists))[2]
    first = {}
    for i,t in enumerate(panel):
        first.setdefault(t.row,i)
    ids = list(first.values())
    even = s.solve(X,Y,np.ones(len(X)))[0]
    one = s.solve(X[ids],Y[ids],s.weights([panel[i] for i in ids]))[0]
    print(name,f"equal rows={even:+.6f} first only={one:+.6f} n={len(ids)}")


if __name__=="__main__":
    args = ArgumentParser(description=__doc__)
    args.add_argument("--window",nargs=2,type=Decimal,metavar=("FROM","TO"),
                      help="one detection/s of loss in this window after every listed tick")
    options = args.parse_args()
    data = s.read()
    hunts = [c.hunt for c in data]
    full = s.select(data)
    primary = [t for t in full if data[t.row].year!=2023]
    if options.window:
        a,b = options.window
        if not 0<=a<b or any(t*s.S != round(t*s.S) for t in (a,b)):
            args.error("use nonnegative increasing seconds on the 0.1 ms grid")
        matrix = np.array([t.design() for t in primary])
        q = response_weights(matrix,s.weights(primary))
        print(f"expected change in beta {q@episode(primary,a,b):+.8f}")
        raise SystemExit(0)
    test(primary,hunts)
    alternatives(primary,hunts,"primary")
    for y in s.HASHES:
        panel = [t for t in full if data[t.row].year==y]
        alternatives(panel,hunts,y)
        if y==2023:
            s.profile(panel,hunts,"2023",data)
