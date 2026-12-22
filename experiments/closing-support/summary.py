"""Derive the decision tables and check the simulation against group moments."""
import csv
from itertools import product
from math import comb, log1p
from pathlib import Path
import sys

from scipy.optimize import brentq

sys.path.insert(0, str(Path(__file__).resolve().parent))
from field import SCENARIOS
from matching import table


def moments(regime, duration, delta, setup=.25, rate=1.):
    m, q, keep, u, share = SCENARIOS[regime]
    x = (duration-setup)*rate*keep
    active = 1-sum(comb(m, j)*q**j*(1-q)**(m-j)/(1+j*x) for j in range(m+1))
    # A = E[1/N ; N>0], B adds the condition of zero in the other
    # visit given both survived. Integrate over a shared Exp(1) rate.
    a = log1p(x)/(1+x)
    b = (log1p(2*x)-log1p(x))/(1+2*x)
    inv = (q*a if m == 1 else 2*q*((1-.75*q)*a+.75*q*b))/active
    var = .625*u-delta**2
    cov = share**2*((.75*u)**2-delta**2)
    active_var = cov+(var-cov)*inv
    return active, m*q*x, active_var*m*duration/active


def cross(regime, delta):
    def diff(**kwargs):
        return moments(regime, 1, delta, **kwargs)[2]-moments(regime, 2, delta, **kwargs)[2]
    return dict(regime=regime, delta=delta, setup_min=60*brentq(lambda t: diff(setup=t), 0, .95),
                potential_per_hour=brentq(lambda v: diff(rate=v), .001, 10))


def grid(out, stem):
    with (out/(stem+".csv")).open() as stream:
        scores = list(csv.DictReader(stream))
    paired = {}
    for s in scores:
        if s["status"] != "run" or float(s["delta"]) not in (0., .10):
            continue
        key = s["law"], s["regime"], int(s["budget"]), int(s["hours"])
        paired.setdefault(key, {})[float(s["delta"])] = s
    for (law, regime, budget, hours), data in paired.items():
        if set(data) != {0., .10}:
            continue
        null, target = data[0.], data[.10]
        decision = ("positive", "small") if stem in ("bounded", "validation") else ("detect", "exclude")
        pos, small = decision
        a, b = float(target[pos+"_lo"]), float(null[small+"_lo"])
        c, d = float(null[pos+"_cond_hi"]), float(target[small+"_cond_hi"])
        row = dict(stream=stem, law=law, regime=regime, budget=budget, hours=hours)
        for k in ("attempts", "groups", "active_med", "pairs_med", "unequal_med"):
            row[k] = target[k]
        row.update(direction=target[pos], exclude=null[small], false_direction=null[pos],
                   false_exclusion=target[small], min_lower=round(min(a, b), 6),
                   max_cond_upper=round(max(c, d), 6), passed=int(min(a,b) >= .8 and max(c,d) <= .06))
        yield row
        if law == "main":
            for case in (null, target):
                n = int(case["groups"])
                active, cases, coeff = moments(regime, hours, float(case["delta"]))
                assert abs(float(case["active_mean"])-active*n) < .015*n
                assert abs(float(case["pairs_mean"])-cases*n) < .04*cases*n
                if budget >= 384:
                    assert abs(budget*float(case["sd_supported"])**2/coeff-1) < .065


if __name__ == "__main__":
    out = Path(sys.argv[1])
    table(out/"crossover.csv", [cross(*args) for args in product(SCENARIOS, (0., .10))])
    rows = [r for stem in ("primary", "verify", "bounded", "validation") for r in grid(out, stem)]
    table(out/"design.csv", rows)
    for key in dict.fromkeys((r["stream"], r["law"], r["regime"]) for r in rows):
        grid_rows = [r for r in rows if tuple(r[k] for k in ("stream", "law", "regime")) == key]
        print(key, "first passing budgets",
              [next((r["budget"] for r in grid_rows if r["hours"] == h and r["passed"]), "-")
               for h in (1, 2, 4)])
    extra = []
    for name in ("primary", "flip", "stress", "missing"):
        with (out/(name+".csv")).open() as stream:
            for r in csv.DictReader(stream):
                if name == "primary" and r["budget"] != "384":
                    continue
                x = {k:r[k] for k in ("law","regime","budget","hours","delta","status")}
                for k in ("mean_supported", "five_nonzero", "detect", "exclude", "naive", "flip",
                          "point", "certify", "positive", "small", "imputed_error"):
                    x[k] = round(float(r[k]), 6) if r.get(k) else ""
                extra.append(dict(stream=name, **x))
    table(out/"stress-checks.csv", extra)
