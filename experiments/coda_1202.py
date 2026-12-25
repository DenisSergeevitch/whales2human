"""T-1202. Depth at a detection gap. Seven reused dates from T-1141."""
from collections import Counter, defaultdict
from pathlib import Path
import runpy
import sys

import numpy as np

S = 10**9
MODES = ("leaked", "fixed", "age", "skip", "future", "strict", "minus", "plus")


def baseline(t, z, midpoint, leaked):
    cutoff = midpoint-1 if leaked else midpoint-120*S
    ends = np.flatnonzero((np.diff(t)>120*S) & (t[:-1]<=cutoff))
    if not len(ends):
        return {}
    medians = defaultdict(list)
    for i in range(8, ends[-1]+1):
        if not np.isfinite(z[i]+z[i-8]) or z[i] < 100:
            continue
        intervals = np.diff(t[i-8:i+1])
        if intervals.min() >= S//5 and intervals.max() <= 3*S//2:
            key = int(z[i]//200), z[i]>z[i-8]
            medians[key].append(np.median(intervals)/S)
    return {k: np.median(v) for k, v in medians.items() if len(v)>=10}


def target(t, j, q, ref, mode):
    start = j if mode in ("leaked", "fixed", "age") else j+1
    if start+8 >= len(t):
        return 2
    if mode not in ("leaked", "fixed", "age", "skip") and t[start+8] > q+20*S:
        return 2
    steps = np.diff(t[start:start+9])
    if steps.min()<S//5 or steps.max()>3*S//2:
        return 2
    return int(np.median(steps)/S >= ref)


def directed(a, b, modes, helper):
    x, z, _ = a
    y, w, ids = b
    lo, hi = max(x[0], y[0]), min(x[-1], y[-1])
    mid = (lo+hi)//2
    ref = baseline(y, w, mid, False)
    old = baseline(y, w, mid, True) if "leaked" in modes else {}
    for q in range(int((mid+10*S-1)//(10*S))*10*S, int(hi-20*S), 10*S):
        B = helper["run_at"](y, q, 8, 3*S//2)
        A = helper["run_at"](x, q, 5, 7*S)
        if not A or not B:
            yield None, "history"
            continue
        i, _ = A
        j, gaps = B
        if min(z[i], w[j])<100 or not np.isfinite([z[i], z[i-5], w[j], w[j-8]]).all():
            yield None, "depth"
            continue
        key = int(w[j]//200), w[j]>w[j-8]
        if key not in ref and key not in old:
            yield None, "bin"
            continue
        if helper["copies"](x, y, q, 4, 5):
            yield None, "shared"
            continue
        strict = "strict" in modes and helper["copies"](x, y, q, 3, 10)
        rate = np.median(gaps)/S
        for mode in modes:
            base = old if mode=="leaked" else ref
            if key not in base or (mode=="strict" and strict):
                continue
            v = base[key]
            yield mode, [target(y,j,q,v,mode), rate, rate-v, int(rate>=v),
                         w[j], w[j]-w[j-8], z[i], z[i]-z[i-5], int(z[i]>z[i-5]),
                         int(q-x[i]>=2*S), (q-y[j])/S, ids[j]]


def collect(path):
    helper = runpy.run_path(str(path/"coda_1141.py"))
    data = helper["load"](Path(sys.argv[1]))
    panels = {k:{} for k in MODES}
    for day, (pair, lag) in helper["PAIRS"].items():
        a = data[day+pair[0]]
        y, w, ids = data[day+pair[1]]
        for shift, modes in ((0, MODES[:6]), (-1, ("minus",)), (1, ("plus",))):
            b = (y+lag*10**7+shift*S, w, ids)
            selected = defaultdict(list)
            rejected = Counter()
            for left, right in ((a,b), (b,a)):
                for mode, row in directed(left, right, modes, helper):
                    if mode:
                        selected[mode].append(row)
                    else:
                        rejected[row] += 1
            print("flow", day, shift, dict(rejected))
            for mode in modes:
                panels[mode][day] = np.asarray(selected[mode], dtype=float).reshape(-1, 12)
    return panels


def forecast(train, test, age):
    def features(t):
        b = t[:,1:6]
        if age:
            b = np.column_stack([b,t[:,10]])
        shared = np.column_stack([b,t[:,6:9]])
        additive = np.column_stack([shared,t[:,9]])
        full = np.column_stack([additive,t[:,6]*t[:,9]])
        return b, shared, additive, full
    y = np.eye(3)[train[:,0].astype(int)]
    outputs = []
    for x, z in zip(features(train), features(test)):
        mu, sd = x.mean(axis=0), x.std(axis=0)
        sd[sd==0] = 1
        x, z = (x-mu)/sd, (z-mu)/sd
        beta = np.linalg.solve(x.T@x+10*np.eye(x.shape[1]), x.T@(y-y.mean(axis=0)))
        p = np.maximum(.001,y.mean(axis=0)+z@beta)
        outputs.append(p/p.sum(axis=1,keepdims=True))
    return np.stack(outputs,axis=1)


def fmt(values):
    return " ".join(f"{v:.7f}" for v in values)


def report(panels, predict):
    for mode, groups in panels.items():
        scores = []
        rng = np.random.default_rng(1187)
        shuffled = []
        totals = np.zeros(3,dtype=int)
        for day, v in groups.items():
            test = v[v[:,9]==1]
            train = np.vstack([a for k,a in groups.items() if k!=day])
            y = np.eye(3)[test[:,0].astype(int)]
            totals += y.sum(axis=0).astype(int)
            p = predict(train, test, mode not in ("leaked","fixed","skip"))
            err = ((y[:,None,:]-p)**2).sum(axis=2)
            scores.append(err.mean(axis=0))
            print("day", mode, day, len(v), len(test), *y.sum(axis=0).astype(int), fmt(scores[-1]))
            if mode in ("leaked","fixed"):
                # Recover the earlier joint screen's permutation comparator.
                draws = []
                for _ in range(50):
                    copy = v.copy()
                    for sign in (0,1):
                        ix = v[:,8]==sign
                        copy[ix,9] = rng.permutation(v[ix,9])
                    draws.append(copy[v[:,9]==1])
                perm = predict(train,np.vstack(draws),False)[:,3].reshape(50,len(test),3)
                shuffled.append(np.mean(np.sum((perm-y)**2,axis=2)))
            if mode=="future":
                k = (err[:,3]-err[:,2]).argmax()
                print("example", day, int(test[k,11]), int(test[k,0]), fmt(p[k,2]), fmt(p[k,3]))
                if "--cases" in sys.argv:
                    for row, probabilities in zip(test,p):
                        print("case", day, int(row[11]), int(row[0]), fmt(probabilities.ravel()))
        scores = np.array(scores)
        delta = scores[:,:3]-scores[:,3:]
        omitted = (delta.sum(axis=0)-delta)/(len(scores)-1)
        print("summary",mode,sum(map(len,groups.values())),totals.sum(),*totals,fmt(scores.mean(axis=0)))
        print("omission",mode,fmt(omitted.min(axis=0)),fmt(omitted.max(axis=0)))
        if shuffled:
            print("historical shuffle", mode, fmt([np.mean(shuffled)]))


if __name__ == "__main__":
    folder = Path(sys.argv[2]) if len(sys.argv)>2 and sys.argv[2]!="--cases" else Path(__file__).parent
    report(collect(folder), forecast)
