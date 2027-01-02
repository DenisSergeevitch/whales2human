"""Reconstruct forecasts with a scalar walk and a separate ridge optimizer."""
from collections import defaultdict
from fractions import Fraction
from math import log, log1p
from pathlib import Path
from statistics import median, pstdev
import csv
import sys

import numpy as np
from scipy.io import loadmat
from scipy.optimize import minimize
from scipy.special import expit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import return_test as main
from inputs import DEPLOYMENTS, bounds
from windows import Device, s06


def boundary():
    # A single forecast after five 0.5 s gaps at t=100, thus issued at 100.8.
    def exercise(ns, future):
        device = Device.__new__(Device)
        device.tag, device.lo, device.hi, device.step = "sw14_106a", 0, 150, -100
        device.p = np.ones(1500)
        a = np.zeros(1500)
        a[1005] = 1.
        a[1009:] = future * np.arange(len(a)-1009)
        device.p[1009:] = future
        device.rough = np.r_[0., 0., np.max(np.lib.stride_tricks.sliding_window_view(abs(np.diff(a)), 3), 1)]
        t = np.r_[np.arange(195, 201)*500_000_000, 100_000_000_000 + ns]
        return list(main.delays(t, device, defaultdict(int)))

    if exercise(800_000_000, 0):
        raise ValueError("issue included a mark at cutoff")
    ok, high, late, short = [exercise(ns, i)[0] for i, ns in enumerate(
        (900_000_000, 1_100_000_000, 1_100_000_001, 800_000_001))]
    for row in (ok, high, late, short):
        if row._replace(outcome=1) != ok or row.cue != 1 or row.early != 0:
            raise ValueError("inputs changed with the future")
    if [v.outcome for v in (ok, high, late, short)] != [1, 1, 0, 0]:
        raise ValueError("closed endpoint")
    print("synthetic: issue, both return limits, one ns, changed future marks and sensors passed")


def scalar(clicks, directory):
    # Load original input again. Share SHA verification (done by main.records),
    # tag and wear metadata, the pressure fault list and the MAT decoder.
    data = {tag: set() for tag in DEPLOYMENTS}
    wear = bounds()
    with open(clicks, encoding="ascii", newline="") as src:
        reader = csv.reader(src, delimiter=" ", skipinitialspace=True)
        next(reader)
        for _, reading, tag, *_ in reader:
            if tag in data and reading != "NA":
                data[tag].add(round(Fraction(reading)*10**9))
    for tag in DEPLOYMENTS:
        mat = loadmat(Path(directory) / (tag+"prh10.mat"), variable_names=["A", "p"])
        acc, p = mat["A"], mat["p"].ravel()

        def maximum(idx):
            return max(sum((float(x)-float(y))**2 for x, y in zip(acc[j-1], acc[j]))**.5
                       for j in range(idx-1, idx+2))

        first, last = wear[tag]
        jump = {"sw15_091a": 6432, "sw15_078c": 16346}.get(tag, -100)
        t = sorted(data[tag])
        wins, losses = 1, 5
        for j in range(5, len(t)-1):
            past = [t[k]-t[k-1] for k in range(j-4, j+1)]
            per, gap = median(past), t[j+1]-t[j]
            if not 400_000_000 <= per <= 10**9 or 5*gap <= 8*per:
                continue
            if min(past) < 250_000_000 or max(past) > 1_500_000_000:
                continue
            if max(abs(x - per) for x in past) * 5 > per:
                continue
            ns = t[j]
            if tag == "sw15_091a":
                if ns - 30*10**9 <= 6432*10**9 <= ns + 2.2*per:
                    continue
                if ns > 6432*10**9:
                    ns -= 11_230_000_000
            left, right = ns/10**9 - 30, (ns + 2.2*per)/10**9
            if left < first or right >= last or left <= jump+30 and right >= jump-30:
                continue
            a, i = ns // 10**8, (ns+per)//10**8
            if any(start-1 <= idx/10 <= stop+1 for idx in (a, a-50)
                   for start, stop in s06.FAULTS.get(tag, ())):
                continue
            heights = [maximum(i-10*k) for k in range(6)]
            if not np.isfinite(heights + [p[a], p[a-50]]).all():
                continue
            cue, early = [int(heights[r] > max(heights[r+1:r+3])) for r in (0, 3)]
            bins = set()
            for k in range(j, -1, -1):
                seconds = (t[j]-t[k])//10**9
                if seconds >= 30:
                    break
                bins.add(seconds)
            rel = [x/per for x in past]
            x = [log(wins/losses), per/10**9, *rel, pstdev(rel), len(bins), p[a],
                 (p[a]-p[a-50])/5, log1p(1000*heights[1]), log1p(1000*heights[2])]
            truth = int(9*per <= 5*gap <= 11*per)
            yield (tag, j+1, truth, cue, early, wins/(wins+losses), x,
                   (ns+1.6*per)/10**9 - (i+1)/10, int(heights[3] > max(heights[1:3])))
            wins, losses = wins+truth, losses+1-truth


def alternative(z, y, fit):
    sd = z[fit].std(axis=0)
    z = (z - z[fit].mean(axis=0))/np.where(sd == 0, 1, sd)
    z = np.column_stack((z, np.ones(len(y))))
    s = (2*y[:, None] - 1)*z
    a = s[fit]

    def cost(w):
        value = np.logaddexp(0., -a @ w).sum() + 5*np.sum(w[:-1]**2)
        grad = -a.T @ expit(-a @ w) + np.r_[10*w[:-1], 0.]
        return value, grad

    opt = minimize(cost, np.zeros(z.shape[1]), jac=True, method="BFGS",
                   options={"gtol": 1e-8, "maxiter": 500})
    if np.max(abs(opt.jac)) > 1e-4:
        raise ArithmeticError(opt.message)
    return np.logaddexp(0, -s[~fit] @ opt.x)


def check(clicks, directory):
    boundary()
    primary = main.records(clicks, directory)
    other = list(scalar(clicks, directory))
    for x, y in zip(primary, other, strict=True):
        if x[:6] != y[:6] or abs(x.lead-y[7]) > 1e-10 or x.reverse != y[8]:
            raise ValueError((x.tag, x.ordinal))
        np.testing.assert_allclose(x.features, y[6], atol=1e-10, rtol=0)
    print("same opportunities, labels, cues, histories, leads", len(other))
    result = main.forecast(primary)
    tag = np.array([r[0] for r in other])
    group = np.array([v[:-1].replace("091", "090").replace("100", "097") for v in tag])
    y = np.array([r[2] for r in other])
    f = np.array([r[5] for r in other])
    m = np.empty_like(result[4])
    m[:, 1] = -np.log(np.where(y, f, 1-f))
    for g in np.unique(group):
        fit = group != g
        rate = y[fit].mean()
        m[~fit, 0] = -np.log(np.where(y[~fit], rate, 1-rate))
        for index, col in enumerate([None, 3, 4], 2):
            z = np.array([r[6] + ([] if col is None else [r[col]]) for r in other])
            m[~fit, index] = alternative(z, y, fit)
    np.testing.assert_allclose(m, result[4], rtol=0, atol=1e-5)
    print("all five losses within 1e-5 per opportunity")
    days = np.array([t[:-1] for t in tag])
    means = [np.mean([m[days == d].mean(0) for d in np.unique(days[group == g])], axis=0)
             for g in np.unique(group)]
    print("equal groups", *(f"{v:.7f}" for v in np.mean(means, axis=0)))


if __name__ == "__main__":
    check(*sys.argv[1:])
