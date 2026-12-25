import csv
import re
import sys
from collections import defaultdict
from decimal import Decimal

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit


def recount(path):
    tags = '061b 078a 085a 090a 091b 097a 100b 106a 114b 115b 119a 133b 134a'.split()
    records = defaultdict(dict)
    with open(path, newline='') as stream:
        for i, row in enumerate(csv.reader(stream)):
            if i and row[0][2:6] in tags:
                clicks = [Decimal(row[-1])]
                for value in row[3:31]:
                    if Decimal(value):
                        clicks.append(clicks[-1]+Decimal(value))
                records[row[0]][i+1] = (row[-2], clicks)
    for rec, data in records.items():
        role = {i: r for i, (r, _) in data.items()}
        start = {i: c[0] for i, (_, c) in data.items()}
        finish = max(c[-1] for _, c in data.values())
        free = Decimal('-Infinity')
        for i in sorted(data, key=start.get):
            t = start[i]
            if t <= free or list(start.values()).count(t) > 1:
                continue
            ages = {j: t-s for j, s in start.items() if t-20 <= s < t}
            a = role[i]
            others = {role[j] for j in ages}-{a}
            if len(others) != 1:
                continue
            b = others.pop()
            last = {j: t-max(x for x in data[j][1] if x < t) for j in ages}
            if min(last.values()) <= Decimal('.6'):
                continue
            aa, bb = [sorted((j for j in ages if role[j] == r), key=ages.get) for r in (a, b)]
            if not aa or ages[aa[0]] > 10:
                continue
            p = aa[0]
            q = next((j for j in bb if ages[j] > ages[p]), None)
            if q is None or not Decimal('.05') < ages[q]-ages[p] <= 10:
                continue
            free = t+Decimal('.8')
            if finish < free:
                continue
            hit = [j for j in data if role[j] == b and Decimal('.05') < start[j]-t <= Decimal('.8')
                   and start[j] < data[i][1][-1]]
            values = []
            for ids in (bb, aa):
                u = [ages[ids[0]], min(last[j] for j in ids),
                     ages[ids[1]]-ages[ids[0]] if len(ids)>1 else 20]
                values.extend(u+[x*x for x in u]+[sum(ages[j]<=5 for j in ids), len(ids)])
            lag = ages[q]-ages[p]
            values.extend([lag, lag*lag, ages[p]-last[p], ages[q]-last[q],
                           ages[bb[0]] < ages[p], ages[p]-last[q] > Decimal('.05')])
            yield rec, [q, p, i, *hit], values


def fit(train, y, test):
    scale = np.std(train, axis=0)
    def transform(x):
        return np.c_[(x-train.mean(axis=0))/np.where(scale, scale, 1), np.ones(len(x))]
    z = transform(train)

    def objective(w):
        eta = z@w
        penalty = np.r_[5*w[:-1], 0]
        return np.logaddexp(0, eta).sum()-y@eta+w@penalty/2, z.T@(expit(eta)-y)+penalty

    result = minimize(objective, np.zeros(z.shape[1]), jac=True, method='BFGS', tol=1e-6)
    assert np.linalg.norm(result.jac, ord=np.inf) < 1e-4
    return expit(transform(test)@result.x)


observed = {}
with open(sys.argv[2]) as output:
    for line in output:
        if line.startswith('window '):
            ids, scores = re.search(r'\(([0-9, ]+)\) (.*?) \[', line).groups()
            observed[tuple(map(int, ids.split(',')))] = list(map(float, scores.split()))

cases = list(recount(sys.argv[1]))
assert len(cases) == len(observed)
tags = np.array([rec[:6] for rec, _, _ in cases])
x = np.array([v for _, _, v in cases], float)
y = np.array([len(ids)>3 for _, ids, _ in cases], float)
expected = np.array([observed[tuple(ids)] for _, ids, _ in cases])
np.testing.assert_array_equal(expected[:, :2], np.c_[x[:, -1], y])
errors = []
for tag in np.unique(tags):
    test = tags == tag
    probs = np.array([fit(m[~test], y[~test], m[test]) for m in (x[:, :8], x[:, :-1], x)]).T
    np.testing.assert_allclose(probs, expected[test, 2:], atol=1e-5)
    errors.append(((probs-y[test, None])**2).mean(axis=0))
print(len(cases), len(set(r for r, _, _ in cases)), y.sum(), x[:, -1].sum(), y@x[:, -1], np.mean(errors, axis=0))
