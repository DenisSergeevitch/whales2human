"""Blocked forecasts from the last two intervals of each retained track."""
import csv
import gzip
import hashlib
import itertools
import json
import math
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from statistics import mean

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TABLES = HERE.parent / "s09-wideband-rows"
RATE = 100000


def verify():
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise ValueError(name)


def read(path):
    with gzip.open(path, 'rt', newline='') as stream:
        yield from csv.DictReader(stream)


def tracks():
    verify()
    meta = json.loads((TABLES / "dates_meta.json").read_text())
    out = {day: defaultdict(list) for day in meta}
    for path in sorted(TABLES.glob("sw_clicks*.gz")):
        for r in read(path):
            direction = tuple(float(r["tau_"+k]) for k in "123")
            out[r["date"]][int(r["whale"])].append((int(r["c"]), direction, float(r["pk16"])))
    for group in out.values():
        for marks in group.values():
            marks.sort()
    return meta, out


def history(marks, i):
    if i < 2:
        return
    x, y, z = marks[i-2:i+1]
    pace = (z[0] - x[0])/2
    change = z[0] - 2*y[0] + x[0]
    if 25000 <= pace <= 150000 and 5*abs(change) <= 2*pace:
        return pace, [pace/RATE, change/pace, z[2], z[2]-y[2]]


def opportunities(day, group):
    ordered = sorted((p[0], k, i) for k, tr in group.items() for i, p in enumerate(tr))
    assert len({t for t, _, _ in ordered}) == len(ordered)
    last = {}
    left = 0
    for index, (t, b, j) in enumerate(ordered):
        while ordered[left][0] <= t - 2*RATE:
            left += 1
        last[b] = j
        hb = history(group[b], j)
        if not hb or t+1.5*hb[0] > 23990000:
            continue
        mb, xb = hb
        for a, i in last.items():
            if a == b:
                continue
            ha = history(group[a], i)
            if not ha:
                continue
            ma, xa = ha
            u, vec, _ = group[a][i]
            sep = math.dist(vec, group[b][j][1])
            offset = abs((u + ma) - (t + mb))
            if u+ma <= t or sep < .080:
                continue
            near = offset <= 3000
            if not near and not 9000 <= offset <= 15000:
                continue
            features = xb + [t/(RATE*240), index-left+1] + xa + [sep, (t-u)/ma, int(near)]
            yield dict(day=day, a=a, b=b, i=i, j=j, t=t, u=u, ma=ma, mb=mb, x=features,
                       near=near)


def gap(seq, j):
    return seq[j+1][0]-seq[j][0] if j+1 < len(seq) else math.inf


def outcomes(r, group):
    ga, gb = gap(group[r['a']], r['i']), gap(group[r['b']], r['j'])
    r.update(late=gb > 1.5*r['mb'], other=ga > 1.5*r['ma'],
             end=math.isinf(gb), double=17*r['mb'] <= 10*gb <= 23*r['mb'])


def model(train, test, cols):
    dates = Counter(r['day'] for r in train)
    w = np.array([len(train)/len(dates)/dates[r["day"]] for r in train])
    y = np.array([float(r['late']) for r in train])
    if y.min() == y.max():
        return np.full(len(test), y[0])
    x = np.array([r['x'][:cols] for r in train])
    center = np.average(x, axis=0, weights=w)
    sd = np.sqrt(np.average((x-center)**2, axis=0, weights=w))
    sd[np.ptp(x, axis=0) == 0] = 1

    def design(values):
        return np.column_stack((np.ones(len(values)), (values-center)/sd))

    matrix = design(x)

    def loss(beta):
        z = matrix @ beta
        penalty = beta.copy()
        penalty[0] = 0
        value = w @ (np.logaddexp(0, z) - y*z) + .5*(penalty @ penalty)
        return value, matrix.T @ (w*(expit(z)-y)) + penalty

    sol = minimize(loss, np.zeros(cols+1), method='BFGS', jac=True, tol=1e-9)
    assert np.max(abs(sol.jac)) < 1e-5
    return expit(design(np.array([r['x'][:cols] for r in test])) @ sol.x)


def score(pred, test, split=False):
    mult = Counter(r["t"] for r in test)
    weights = [1/mult[r["t"]] if split else 1 for r in test]
    losses = [np.average((p - [r["late"] for r in test])**2, weights=weights) for p in pred]
    return np.array(losses + [losses[0]-losses[2], losses[1]-losses[2]])


def show(label, values):
    print(label, *(f"{v:+.7f}" for v in values))


def run():
    _, data = tracks()
    by_day, risk = {}, {}
    print("day marks tracks B_times near [B_late A_late either end double] flank [same]")
    for day, group in sorted(data.items()):
        rows = list(opportunities(day, group))
        for r in rows:
            outcomes(r, group)
        by_day[day] = rows
        cells = [[r for r in rows if r["near"] == near] for near in (True, False)]
        counts = []
        for cell in cells:
            counts += [len(cell), sum(r["late"] for r in cell), sum(r["other"] for r in cell),
                       sum(r["late"] or r["other"] for r in cell), sum(r["end"] for r in cell),
                       sum(r["double"] for r in cell)]
        print(day, sum(map(len, group.values())), len(group), len({r['t'] for r in rows}), *counts)
        if all(cells):
            risk[day] = mean(r["late"] for r in cells[0])-mean(r["late"] for r in cells[1])
    print("day B_context both_histories near_added gain_vs_context gain_vs_both risk_delta")
    primary, weighted, buffered = [], [], []
    for day in risk:
        test = by_day[day]
        for buffer in (0, 1):
            train = [r for d, rows in by_day.items()
                     if abs((date.fromisoformat(d)-date.fromisoformat(day)).days) > buffer for r in rows]
            pred = [model(train, test, cols) for cols in (6, 12, 13)]
            if buffer:
                buffered.append(score(pred, test))
            else:
                primary.append(score(pred, test))
                weighted.append(score(pred, test, True))
                show(day, [*primary[-1], risk[day]])
    show("primary", [*np.mean(primary, axis=0), mean(risk.values())])
    show("per_B", np.mean(weighted, axis=0))
    show("adjacent_out", np.mean(buffered, axis=0))
    gains = np.array(primary)[:, -1]
    for i, day in enumerate(risk):
        show("omit_"+day, [np.mean(np.delete(gains, i))])
    flips = sum(abs(np.dot(gains, s)) >= abs(gains.sum())-1e-12
                for s in itertools.product((-1, 1), repeat=len(gains)))
    print("sign_flips", flips, 2**len(gains))
    take = [r for day in risk for r in by_day[day]]
    print("eligible_dates rows near flank B_decisions", len(risk), len(take),
          sum(r["near"] for r in take), sum(not r["near"] for r in take),
          len({(r["day"], r["t"]) for r in take}))
    for kind in (True, False):
        group = [r for r in take if r['near']==kind]
        for late in (True, False):
            examples = [r for r in group if r['late']==late]
            if examples:
                r = examples[0]
                print("near", kind, "late", late, "example day A B sample", r["day"], r["a"], r["b"], r["t"])


if __name__ == "__main__":
    run()
