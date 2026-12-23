import csv
import math
import sys
from bisect import bisect_right
from decimal import Decimal
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat
from scipy.optimize import minimize
from scipy.special import expit

root = Path(sys.argv[1])
pairs = [("119a", "119b", 187017), ("061b", "061c", 383384),
         ("078a", "078c", 246684), ("090a", "090b", 144972),
         ("091a", "091b", 201147)]
offsets = {}
partner = {}
for a, b, centis in pairs:
    offsets.update({a: 0, b: centis})
    partner.update({a: b, b: a})
heads = {}
clicks = {}
for tag in offsets:
    path, = (root/"S06").glob(f"sw*_{tag}prh10.mat")
    heads[tag] = loadmat(path, variable_names=["head"])["head"].flatten().astype(float)
    clicks[f'"{path.stem[:9]}"'.encode()] = []
with (root/"clall.txt").open("rb") as f:
    next(f)
    for n, line in enumerate(f, 2):
        _, s, key, _ = line.split()
        if key in clicks:
            clicks[key].append((round(Decimal(s.decode())*1000000), n))
marks = {key.decode()[-5:-1]: sorted(v) for key, v in clicks.items()}


def window(tag, second):
    end = second*1000000-offsets[tag]*10000
    seq = marks[tag]
    lo = bisect_right(seq, (end-10000000, math.inf))
    hi = bisect_right(seq, (end, math.inf))
    good = [(seq[j][0]-seq[j-1][0], seq[j]) for j in range(max(1, lo), hi)
            if 280000 <= seq[j][0]-seq[j-1][0] <= 1500000]
    assert len(good) >= 6 and good[-1][1][0] >= end-2000000
    return median([g for g, _ in good]), good[-1][1][1]


def bearing(tag, second):
    i = (second*100-offsets[tag])//10
    values = heads[tag][i-9:i+1]
    return math.degrees(math.atan2(sum(map(math.sin, values)), sum(map(math.cos, values))))


with (root/"reversal.csv").open() as f:
    rows = list(csv.DictReader(f))
assert len({(r["B"], r["t"]) for r in rows}) == len(rows)
for row in rows:
    b, t = row["B"], int(row["t"])
    a = partner[b]
    for key, tag in [("A", a), ("B", b)]:
        previous, _ = window(tag, t-15)
        recent, locator = window(tag, t-5)
        assert locator == int(row["line"+key])
        if key == "A":
            assert int(row["cue"]) == (recent < previous)
    h = [bearing(b, t+j) for j in (-10, -5, 0, 10)]
    first, last, future = [math.remainder(y-x, 360) for x, y in zip(h, h[1:])]
    assert first*last > 0 and abs(last) >= 1 and abs(first+last) >= 5
    assert int(row["y"]) == (last*future < 0 and abs(future) >= 5)


def fit(x, y, test):
    mean, sd = x.mean(0), x.std(0)
    m = np.column_stack([np.ones(len(x)), (x-mean)/sd])

    def objective(w):
        eta = m @ w
        value = (np.logaddexp(0, eta)-y*eta).sum()+5*w[1:] @ w[1:]
        return value, m.T @ (expit(eta)-y)+10*np.r_[0, w[1:]]

    opt = minimize(objective, np.zeros(m.shape[1]), jac=True, method="BFGS",
                   options={"gtol": 1e-8})
    return expit(opt.x[0]+(test-mean)/sd @ opt.x[1:])


days = np.array([r["B"][:3] for r in rows])
x = np.array([[float(v) for v in list(r.values())[8:-4]] for r in rows])
cue, y, p, q, updated, gain = np.array([[float(r[k]) for r in rows]
                                       for k in "cue y p q updated gain".split()])
terms = []
for day in ["119", "061", "078", "090", "091"]:
    test = days == day
    train = (~test) & (days != "091")
    for label, fitted in [(cue, q), (y, p)]:
        assert max(abs(fit(x[train], label[train], x[test])-fitted[test])) < 1e-6
    r = (p*(1-p)*(cue-q))[test]
    base = p[test]
    target = y[test]
    assert np.allclose(updated[test], base+.4*r)
    delta = 2*r*(target-base)
    assert max(abs(.4*delta-.16*r*r-gain[test])) < 1e-12
    terms.append([delta.mean(), (r*r).mean(), ((target-base)**2).mean()])
    print(day, test.sum(), int(target.sum()), gain[test].mean())
for linear, quad, loss in [np.mean(terms[:4], axis=0), terms[-1]]:
    print("base", loss, "updated", loss-.4*linear+.16*quad,
          "upper bound", max(0, linear)**2/(4*quad))
for subset in (days != "091", days == "091"):
    print("depth separation", sum(abs(x[subset, 7]-x[subset, 10]) > 100),
          "classification errors", sum((updated[subset] >= .5) != y[subset]))
