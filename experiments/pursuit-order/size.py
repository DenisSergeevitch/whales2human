"""After scoring. Best common update and a clock sweep on the close pair."""
import runpy
from pathlib import Path

import numpy as np


mod = runpy.run_path(str(Path(__file__).with_name("wait.py")))
tracks = mod["read"]()
opportunities = mod["opportunities"]
allrows = opportunities(tracks)


def predictions(test, train):
    y = np.array([r.wait for r in test])
    x = np.array([r.x for r in train])
    means, change = [], []
    for issue in test:
        subset = np.argsort(np.abs(x-issue.x).sum(1), kind="stable")[:25]
        means.append(np.mean([train[i].wait for i in subset]))
        change.append(np.mean([train[i].compression for i in subset])-issue.compression)
    return np.column_stack((y, means, change, np.full(len(test), 1/len(test))))


def best(data):
    y, m, d, w = data.T
    w = w/w.sum()

    def mse(step):
        return w @ ((np.clip(m + step*d, 0, 30)-y)**2)

    edges = sorted({0., 30.} | {v for p, q in zip(m, d) if q
                                 for v in (-p/q, (30-p)/q) if 0<v<30})
    candidates = set(edges)
    for a, b in zip(edges, edges[1:]):
        mid = m+d*(a+b)/2
        active = w*((mid>0)&(mid<30))
        curve = active @ (d*d)
        if curve > 0:
            candidates.add(np.clip((active @ (d*(y-m)))/curve, a, b))
    step = min(candidates, key=mse)
    print(len(data), "joint", round(mse(0), 6), "planned", round(mse(2), 6),
          "best step", round(step, 4), "optimistic saving %", round(100*(1-mse(step)/mse(0)), 4))


fits = []
for group in range(7):
    train = [r for r in allrows if r.group!=group]
    test = [r for r in allrows if r.group==group]
    fits.append(predictions(test, train))
print("Tune on the scored rows, with clipping. Equal groups then equal rows")
full = np.vstack(fits)
best(full)
full[:, 3] = 1
best(full)
print("Pair 241 only")
best(fits[3])
prior = [r for r in allrows if r.group!=3]
print("241a offset seconds, n, joint and ordered MSE, saving %")
for sec in range(-15, 16):
    copy = dict(tracks)
    for k in ("BUZZ", "RC"):
        copy["241a", k] = [(a+sec*1000, b+sec*1000) for a, b in tracks["241a", k]]
    subset = [r for r in opportunities(copy) if r.group==3]
    y, m, d, w = predictions(subset, prior).T
    loss = np.mean((m-y)**2)
    moved = np.mean((np.clip(m+2*d, 0, 30)-y)**2)
    print(sec, len(y), round(loss, 6), round(moved, 6), round(100*(1-moved/loss), 4))
