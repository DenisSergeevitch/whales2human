"""Year-held-out prediction conditional on recorded timing."""
import sys
from pathlib import Path
from collections import Counter

import numpy as np
from scipy.special import expit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import support


def panel(paths, disjoint):
    counts = Counter()
    for day, seq in support.sessions(*paths, counts):
        used = set()
        for typ, wait, a, b in sorted(support.match(seq, counts),
                                      key=lambda x: sorted([x[2][0], x[3][0]])):
            endpoints = set(a[3:] + b[3:])
            if disjoint and used & endpoints:
                continue
            used.update(endpoints)
            for adj, (_, n, share, _, j) in [(1,a), (0,b)]:
                yield day, typ, (wait,n,share), adj, int(seq[j][1] == typ)


def fit(x, y):
    w = np.zeros(x.shape[1])
    penalty = np.eye(len(w))
    penalty[0,0] = 0
    for _ in range(100):
        p = expit(x@w)
        h = (x.T*(p*(1-p)))@x + penalty
        step = np.linalg.solve(h, x.T@(p-y)+penalty@w)
        w -= step
        if max(abs(step)) < 1e-10:
            return w
    raise RuntimeError("no convergence")


def score(paths, disjoint):
    day, typ, z, adj, y = map(np.array, zip(*panel(paths, disjoint)))
    year = np.array([s[:4] for s in day])
    err = np.zeros((len(day),2))
    print("disjoint", disjoint, "sets dates years", len(y)//2,len(set(day)),len(set(year)))
    for yr in sorted(set(year)):
        train = year != yr
        sd = z[train].std(axis=0)
        scaled = (z-z[train].mean(axis=0))/np.where(sd==0,1,sd)
        x = np.column_stack([np.ones(len(day)),scaled,typ[:,None]==np.unique(typ[train])])
        for k, design in enumerate((x,np.column_stack([x,adj]))):
            w = fit(design[train], y[train])
            err[~train,k] = (expit(design[~train]@w)-y[~train])**2
    dates = sorted(set(day))
    daily = []
    print("date sets near interrupted baseline augmented")
    for d in dates:
        mask = day == d
        row = [y[mask & (adj==v)].mean() for v in [1,0]] + list(err[mask].mean(axis=0))
        daily.append(row)
        print(d,mask.sum()//2,*("%.8f"%v for v in row))
    near, other, base, full = np.mean(daily,axis=0)
    gain = np.array([a-b for _,_,a,b in daily])
    boot = np.random.default_rng(4403).choice(gain,(10000,len(dates))).mean(axis=1)
    lo, hi = np.quantile(boot,[.025,.975])
    omissions = []
    for yr in sorted(set(year)):
        omissions.append(np.mean([v for d,v in zip(dates,gain) if d[:4]!=yr]))
        print("omit",yr,"%.8f"%omissions[-1])
    print("means %.8f %.8f %.8f %.8f"%(near,other,base,full))
    print("relative %.8f difference %.8f interval %.8f %.8f"%(1-full/base,base-full,lo,hi))
    print("criteria",bool(near>other and 1-full/base>=.01 and lo>0 and min(omissions)>0))


if __name__ == "__main__":
    for disjoint in [False,True]:
        score(sys.argv[1:],disjoint)
