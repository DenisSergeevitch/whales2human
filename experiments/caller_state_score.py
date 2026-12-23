"""Shared loader and date-held-out scorer for three caller-state tests."""
from collections import Counter, defaultdict
from pathlib import Path
import csv
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

import masked
import vowel_move as vm
from recipient_turn import PRIMARY, sensors


def panel(root, automated):
    tags = defaultdict(list)
    names = {}
    with masked.checked(root, "Assayag/roles.csv").open() as stream:
        for i, row in enumerate(csv.DictReader(stream), 2):
            c = vm.Coda(i, row)
            tags[c.tag].append(c)
            names[i] = row["Name"]
    flags = vm.flags(tags, {tag: tag[:3] for tag in tags})

    def table(name):
        with vm.checked(root, "S58B/" + name + ".csv").open() as stream:
            rows = list(csv.DictReader(stream))
        index = {r["codanum"]: r for r in rows}
        assert len(rows) == len(index)
        return index

    md, sp = table("codamd"), table("codasp")
    counts = Counter()
    result = []
    for tag, date in PRIMARY.items():
        p, pitch, _ = sensors(root, tag, date)
        earlier = []
        for c in sorted(tags[tag], key=lambda v: v.start):
            m = md.get(c.num, {})
            v = sp.get(c.num, {}) if automated else m
            label = v.get("autovbycoda" if automated else "handv")
            i = int(c.start * 10)
            if not c.valid or c.n < 3:
                counts["role or gaps"] += 1
            elif (tag, c.row) in flags:
                counts["disputed"] += 1
            elif (any(r.get("focal") != "True" or r.get("whale") != names[c.row]
                      for r in (m, v)) or abs(float(m["Duration"]) - sum(c.gaps)) > .001):
                counts["metadata"] += 1
            elif label not in ("a", "i"):
                counts["category"] += 1
            elif i < 100 or c.end * 10 >= len(p):
                counts["coverage"] += 1
            else:
                prior = next((y for a, y in reversed(earlier)
                              if a.end < c.start and c.start - a.start <= 30), None)
                y = int(label == "i")
                earlier.append((c, y))
                dz = float(p[i]) - float(p[i-100])
                result.append(dict(tag=tag, code=c.num, kind=c.ctype, y=y,
                                   duration=np.log(sum(c.gaps)), clicks=c.n,
                                   history=int(prior is not None), previous=prior or 0,
                                   depth=p[i], pitch=pitch[i], down=dz > 5, up=dz < -5,
                                   lag=p[i-600] if i >= 600 else np.nan))
    print("automated" if automated else "manual", counts, "kept", len(result),
          "history", sum(r["history"] for r in result))
    return result


def fit(train, y, test):
    mu, sd = train.mean(0), train.std(0)
    sd[sd < 1e-12] = 1

    def design(x):
        return np.column_stack((np.ones(len(x)), (x-mu)/sd))

    z = design(train)

    def loss(b):
        s = z @ b
        value = (np.logaddexp(0, s) - y*s).sum() + 5*(b[1:] @ b[1:])
        return value, z.T @ (expit(s)-y) + np.r_[0, 10*b[1:]]

    res = minimize(loss, np.zeros(z.shape[1]), method="L-BFGS-B", jac=True,
                   options={"ftol": 1e-14, "gtol": 1e-8, "maxiter": 1000})
    assert res.success and np.max(abs(res.jac)) < .001
    return design(test) @ res.x, res.x[1:]/sd


def score(rows, baseline, added, rotate=False):
    types = sorted({r["kind"] for r in rows})
    fields = ["duration", "clicks", "history", "previous"] + baseline + added
    x = np.array([[r[k] for k in fields] + [r["kind"] == t for t in types]
                  for r in rows], dtype=float)
    y = np.array([r["y"] for r in rows])
    tag = np.array([r["tag"] for r in rows])
    keep = [i for i, k in enumerate(fields + [None]*len(types)) if k not in added]
    gains, losses, shifts, errors = [], [], [], []
    worst = (-np.inf, None)
    for name in PRIMARY:
        test = tag == name
        if not test.any():
            continue
        def logits(a):
            return fit(a[~test], y[~test], a[test])
        base, _ = logits(x[:, keep])
        full, weights = logits(x)
        slopes = {k:float(weights[fields.index(k)]) for k in added}
        pred = expit(np.column_stack((base, full)))
        err = (pred - y[test, None])**2
        losses.append(err.mean(0))
        errors.append(((pred >= .5) != y[test, None]).sum(0))
        gains.append(losses[-1][0]-losses[-1][1])
        print(name, test.sum(), y[test].sum(), *losses[-1], "gain", gains[-1], "slopes", slopes)
        if rotate:
            d = x[test, fields.index("depth")]
            shifted = np.array([np.roll(d, k) for k in range(1, len(d))])
            shifts.append(np.mean((expit(full + slopes["depth"]*(shifted-d))-y[test])**2))
        for i, j in enumerate(np.flatnonzero(test)):
            if err[i, 1]-err[i, 0] > worst[0]:
                worst = (err[i, 1]-err[i, 0], (name, rows[j]["code"], y[j], *pred[i]))
            if "--details" in sys.argv:
                print("case", name, rows[j]["code"], y[j], *pred[i])
    omit = (sum(gains)-np.array(gains))/(len(gains)-1)
    print("mean", *np.mean(losses, axis=0), "gain", np.mean(gains),
          "wins", sum(g > 0 for g in gains), "errors", np.sum(errors,axis=0),
          "omit", min(omit), max(omit))
    print("worst", worst)
    if rotate:
        print("rotated", np.mean(shifts), "current wins", sum(np.array(shifts)>np.array(losses)[:,1]))


def run(baseline, added, extra=None):
    for auto in (False, True):
        rows = panel(Path(sys.argv[1]), auto)
        score(rows, baseline, added, rotate=extra is not None)
        if extra:
            extra(rows)
