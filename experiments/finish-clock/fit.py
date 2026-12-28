"""Forecast a mate's next marked start on unfamiliar pairs and housing settings.

Run with assertions enabled. A new local folder holds the private audit tables.
Use one BLAS thread. No raw annotations or per-landmark files go into the PR.
"""
import argparse
import csv
import gzip
import hashlib
import math
from bisect import bisect_right
from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.sparse import csr_matrix
from scipy.special import expit


SOURCE = "8451a78dee4c176cc022f2b9c8e83aaeaecde6768a4ecfe10f15dd598dd7338d"
DEFAULT = Path("experiments/marmoset-call-again/cage-kinds.csv.gz")
PAIRS = range(1, 11)
SETTINGS = ("together", "1-out", "2-out")
DIRECTIONS = ("together", "out")
RULES = ("H", "mid", "end", "late")
CATS = ("a10", "d20", "kindA", "ageB", "ageA", "kindB", "A10", "A30", "B10", "B30")
KEY = ("pair", "setting", "target", "tick")
FIELDS = (*KEY, "y", "a", "d", *CATS, *RULES[1:])
OFFSETS = [sign * (50 + 5*j) for j in range(20) for sign in (-1, 1)]
AGES = [0, 2, 4, 8, 16, 32, 64, 128, 256]  # tenths
BITS = 1000 / math.log(2)
SEC = 10**16
TICK = SEC // 10
MISSING = "<missing>"


def exact(value):
    x = Decimal(value)
    if not x.is_finite() or int(x*SEC) != x*SEC:
        raise ValueError("unrepresentable timestamp")
    return int(x*SEC)


def seconds(x):
    return format(Decimal(int(x))/SEC, "f")


def ceil(x):
    return -(-x // TICK)


@dataclass(order=True, frozen=True)
class Call:
    start: int
    line: int
    end: int
    kind: str


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SOURCE:
        raise ValueError("check compressed S2627C extract")
    by = defaultdict(list)
    with gzip.open(path, "rt", encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            pair, animal = int(r["pair"]), int(r["animal"])
            start, end = exact(r["start_s"]), exact(r["end_s"])
            if animal not in (1, 2) or end < start:
                raise ValueError(line)
            by[pair, r["setting"], animal].append(
                Call(start, line, end, r["kind"].strip() or MISSING))
    assert set(by) == {(i, s, a) for i in PAIRS for s in SETTINGS for a in (1, 2)}
    return {k: sorted(v) for k, v in by.items()}


def running(rows, grid):
    """Grid history. Ceiling in tenths preserves x <= t and x > t exactly.

    Historical maximum end is used only to test the activity guard. If any
    ongoing call would make it unavailable, the guard has already failed.
    """
    starts = np.array([ceil(r.start) for r in rows], dtype=np.int64)
    ends = np.maximum.accumulate([-10**12] + [ceil(r.end) for r in rows])
    kinds = np.array([MISSING] + [r.kind for r in rows])
    n = np.searchsorted(starts, grid, side="right")
    age = grid - ends[n]
    return {
        "legal": age >= 1,
        "age": np.searchsorted(AGES, age, side="right") - 1,
        "kind": kinds[n],
        "10": np.minimum(5, n - np.searchsorted(starts, grid-100, side="right")),
        "30": np.minimum(10, n - np.searchsorted(starts, grid-300, side="right")),
        "outcome": (np.searchsorted(starts, grid+1, side="right") > n).astype(int),
    }


def coverage(a, b):
    return ceil(min(a[0].start, b[0].start) + 45*SEC), (
        max(a[-1].start, b[-1].start) - 15*SEC) // TICK


class Stream:
    """A's admissible ticks and an indexed B history over the full shift range."""

    def __init__(self, key, a, b, limits):
        self.key = key
        left, right = limits
        prev = -10**12
        records = []
        for i, c in enumerate(a):
            d = c.end - c.start
            first = max(left, ceil(c.start), max(prev, ceil(c.end)) + 1)
            stop = min(right + 1, ceil(c.start) + 15)
            if i+1 < len(a):
                stop = min(stop, ceil(a[i+1].start))
            for tick in range(first, stop):
                age = tick*TICK - c.start
                records.append((tick, age, d, c.kind, bisect_right(AGES, tick-prev)-1))
            prev = max(prev, ceil(c.end))
        tick, age, dur, kind, previous = zip(*records) if records else ((),)*5
        t = np.asarray(tick, dtype=np.int64)
        aa = np.asarray(age, dtype=np.int64)
        dd = np.asarray(dur, dtype=np.int64)
        # Only selected, completed calls with durations below 1.5 s reach here.
        history = running(a, t)
        assert np.all(history["legal"])
        self.fixed = dict(tick=t, a=aa, d=dd, a10=aa//TICK, d20=dd//(TICK//2),
                          kindA=np.asarray(kind, dtype=str), ageA=np.array(previous, dtype=int),
                          A10=history["10"], A30=history["30"])
        for k, name in enumerate(RULES[1:], 1):
            distance2 = 2*aa - k*dd
            self.fixed[name] = ((distance2 >= 2*TICK) & (distance2 < 10*TICK)).astype(int)
        self.origin = left + min(OFFSETS)
        self.other = running(b, np.arange(self.origin, right+max(OFFSETS)+1))

    def select(self, offset=0):
        where = self.fixed["tick"] + offset - self.origin
        mask = self.other["legal"][where]
        idx = where[mask]
        out = {name: arr[mask] for name, arr in self.fixed.items()}
        out.update({k: np.full(len(idx), v) for k, v in zip(KEY[:3], self.key)})
        for col, label in (("ageB", "age"), ("kindB", "kind"), ("B10", "10"),
                           ("B30", "30"), ("y", "outcome")):
            out[col] = self.other[label][idx]
        return out


def stack(tables):
    return {k: np.concatenate([r[k] for r in tables]) for k in FIELDS}


def direction(setting):
    return "together" if setting == "together" else "out"


def gather(streams, offset=0):
    parts = defaultdict(list)
    for stream in streams:
        pair, setting, _ = stream.key
        parts[direction(setting), pair].append(stream.select(offset))
    return {k: stack(v) for k, v in parts.items()}


def encode(rows):
    """Column 0 is a free intercept. Retain all observed category levels."""
    cols = [("intercept", ""), ("a", ""), ("d", "")]
    labels = []
    for k in CATS:
        levels, idx = np.unique(rows[k], return_inverse=True)
        labels.append(idx + len(cols))
        cols.extend((k, str(level)) for level in levels)
    idx = np.column_stack(labels).astype(np.int32, copy=False)
    n, width = idx.shape
    design = csr_matrix((np.ones(n*width), idx.ravel(),
                         np.arange(0, (n+1)*width, width, dtype=np.int32)),
                        shape=(n, len(cols)))
    return cols, design


def objective(rows, design, rule):
    n = len(rows["y"])
    signed = 1.0 - 2.0*rows["y"]
    small = np.column_stack([np.ones(n), rows["a"]/SEC, rows["d"]/SEC] +
                            ([] if rule == "H" else [rows[rule]]))
    transpose = design.T

    def value(theta):
        weights = theta[:design.shape[1]]
        free = theta[:3] if rule == "H" else np.r_[theta[:3], theta[-1]]
        eta = design @ weights + small @ free
        z = signed * eta
        loss = np.log1p(np.exp(-np.abs(z))).sum() + np.maximum(z, 0).sum()
        residual = expit(z)*signed
        gradient = theta.copy()
        gradient[0] = 0
        gradient[:len(weights)] += transpose @ residual
        slopes = residual @ small
        gradient[:3] += slopes[:3]
        if rule != "H":
            gradient[-1] += slopes[-1]
        return loss + 0.5*(theta[1:] @ theta[1:]), gradient

    return value


def gradient_check(fun, size):
    x = np.linspace(-.2, .3, size)
    _, grad = fun(x)
    step = 1e-5
    for j in range(size):
        diff = np.zeros(size)
        diff[j] = step
        fd = (fun(x+diff)[0]-fun(x-diff)[0])/(2*step)
        assert abs(fd-grad[j]) <= 1e-5 * max(1., abs(grad[j])), (j, fd, grad[j])


def fit(rows, rule, cols, design):
    labels = cols + ([] if rule == "H" else [(rule, "")])
    result = minimize(objective(rows, design, rule), np.zeros(len(labels)),
                      method="L-BFGS-B", jac=True,
                      options=dict(maxiter=2000, ftol=1e-12, gtol=1e-7))
    if not result.success or not np.isfinite(result.x).all():
        raise RuntimeError(f"withhold verdict: {result.message}")
    return dict(zip(labels, result.x)), result.nit, np.abs(result.jac).max()


def predict(rows, coef):
    eta = (coef["intercept", ""] + coef["a", ""]*(rows["a"]/SEC)
           + coef["d", ""]*(rows["d"]/SEC))
    for key in CATS:
        levels, idx = np.unique(rows[key], return_inverse=True)
        eta += np.array([coef.get((key, str(v)), 0.) for v in levels])[idx]
    for name in RULES[1:]:
        if (name, "") in coef:
            eta += coef[name, ""]*rows[name]
    return eta


def likelihood(logits, y):
    return -np.logaddexp(0., (1 - 2*y)*logits)


def contrast(scores, y):
    return BITS * (likelihood(scores["end"], y) - likelihood(scores["H"], y)).mean()


def check_synthetic():
    def c(start, end, i, kind="a"):
        return Call(exact(start), i, exact(end), kind)

    a = [c("0","0.1",1), c("0","0.3",2,"later"), c("2","3",3),
         c("2.1","2.4",4), c("4","4.1",5)]
    b = [c("0.5","0.6",1),c("0.6","0.7",2),c("0.6","0.8",3)]
    stream = Stream((1,"together",2), a, b, (0,55))
    rows = stream.select()
    where = set(rows["tick"])
    assert 3 not in where and 4 in where and rows["kindA"][0]=="later"
    assert rows["y"].sum()==1 and rows["y"][0]==1 and rows["end"][0]==1
    assert not where.intersection(range(5,9)) and 9 in where
    assert 14 in where and 15 not in where
    assert 30 not in where and 31 in where and 36 not in where
    assert rows["ageA"][0]==1 and rows["ageB"][0]==8
    assert not rows["end"][rows["tick"]==46].item()  # exactly 0.5 after end
    # Every target onset can be credited at most once across adjacent bins.
    probe = running(b, np.arange(12))
    assert np.array_equal(np.where(probe["outcome"])[0], [4,5])
    for rule in RULES:
        cols, mat = encode(rows)
        gradient_check(objective(rows, mat, rule), len(cols)+int(rule!="H"))


def truncation(a, b, stream):
    # Recompute a landmark with only calls started by its cutoff. Replacing an
    # unfinished end and kind cannot influence either predictors or eligibility.
    def past(rows, tick):
        now = tick*TICK
        return [r if r.end <= now else Call(r.start, r.line, now+SEC, "hidden")
                for r in rows if r.start <= now]

    real = stream.select()
    ticks = stream.fixed["tick"]
    for t in ticks[::max(1,len(ticks)//6)]:
        t = int(t)
        cropped = Stream(stream.key, past(a,t), past(b,t), (t,t)).select()
        for name in FIELDS:
            if name != "y":
                assert np.array_equal(cropped[name], real[name][real["tick"]==t]), (name,t)


def export_rows(path, rows):
    with gzip.open(path, "wt", encoding="utf-8", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(FIELDS)
        names = [k for k in FIELDS if k not in ("a", "d")]
        for i in range(len(rows["y"])):
            record = {k: rows[k][i] for k in names}
            for col in ("a", "d"):
                record[col] = seconds(rows[col][i])
            wr.writerow([record[k] for k in FIELDS])


def describe(v):
    data = np.asarray(v)
    omit = (data.sum() - data)/(len(data)-1)
    return data.mean(), omit.min(), omit.max()


def primary(actual, private):
    fitted = {}
    with open(private/"coef.csv", "w", encoding="utf-8", newline="") as c, \
            gzip.open(private/"pred.csv.gz", "wt", encoding="utf-8", newline="") as p:
        cw, pw = csv.writer(c), csv.writer(p)
        cw.writerow(["direction","pair","rule","feature","level","value"])
        pw.writerow((*KEY, *RULES))
        for d in DIRECTIONS:
            alt = "out" if d == "together" else "together"
            for pair in PAIRS:
                train = stack([actual[alt,i] for i in PAIRS if i != pair])
                test = actual[d,pair]
                if not len(test["y"]) or len(np.unique(train["y"])) < 2:
                    raise RuntimeError("withhold verdict: empty target or constant training label")
                cols, mat = encode(train)
                print("fit",d,pair,len(train["y"]),len(test["y"]),flush=True)
                forecasts = {}
                for rule in RULES:
                    coef, iterations, residual = fit(train,rule,cols,mat)
                    for (feature, level), weight in coef.items():
                        cw.writerow((d,pair,rule,feature,level,format(weight,".17g")))
                    forecasts[rule] = predict(test, coef)
                    fitted[d,pair,rule] = coef
                    print("  ",rule,iterations,format(residual,".4g"),
                          "--" if rule=="H" else format(coef[rule,""],".7f"),flush=True)
                for row in zip(*(test[k] for k in KEY), *(forecasts[k] for k in RULES)):
                    pw.writerow((*row[:4], *(format(x,".17g") for x in row[4:])))
    return fitted


def main_scores(actual, fitted):
    verdict = True
    viable = True
    for d in DIRECTIONS:
        print(d, "pair n hits H mid end late end-H end-mid end-late mean_oracle sd_oracle")
        scores, expected, variances = [], [], []
        good = 0
        for i in PAIRS:
            rows = actual[d,i]
            y = rows["y"]
            good += int(len(np.unique(y))==2 and len(np.unique(rows["end"]))==2)
            eta = {k: predict(rows, fitted[d,i,k]) for k in RULES}
            raw = {k: BITS*likelihood(eta[k], y).mean() for k in RULES}
            diffs = [raw["end"]-raw[k] for k in ("H","mid","late")]
            scores.append([*raw.values(), *diffs])
            prob = expit(eta["end"])
            delta = eta["end"]-eta["H"]
            ll0 = np.logaddexp(0., eta["H"])-np.logaddexp(0., eta["end"])
            expected.append(BITS*(ll0+prob*delta).mean())
            variances.append((BITS/len(y))**2 * np.sum(prob*(1-prob)*delta**2))
            print(i,len(y),sum(y),*(f"{v:.8f}" for v in (*scores[-1],expected[-1],
                                                            math.sqrt(variances[-1]))))
        union = stack([actual[d,i] for i in PAIRS])
        print("landmarks, hits, qualifying pairs",len(union["y"]),union["y"].sum(),good)
        viable &= good >= 8
        for k in RULES[1:]:
            pos = sum(fitted[d,i,k][k,""] > 0 for i in PAIRS)
            print(k,"positive slopes, on, differs from end", pos,
                  union[k].sum(),(union[k]!=union["end"]).sum())
        print("mean, min and max over target-pair omissions")
        for j,k in enumerate((*RULES,"end-H","end-mid","end-late")):
            avg, lo, hi = describe(np.array(scores)[:,j])
            print(k, f"{avg:.10f} {lo:.10f} {hi:.10f}")
            if j>=4:
                verdict &= avg>0 and lo>0
        print("oracle mean, SD",np.mean(expected),math.sqrt(sum(variances))/len(PAIRS))
    return verdict, viable


def shifts(streams, fitted, private):
    means = defaultdict(dict)
    with open(private/"shifts.csv","w",encoding="utf-8",newline="") as f:
        writer = csv.writer(f)
        writer.writerow(("direction","pair","delta","n","y","gain"))
        for delta in [0,*OFFSETS]:
            samples = gather(streams,delta)
            for d in DIRECTIONS:
                per_pair = []
                for i in PAIRS:
                    rows = samples[d,i]
                    y = rows["y"]
                    if len(y)==0:
                        raise RuntimeError("withhold verdict: empty displaced pair")
                    pred = {k: predict(rows,fitted[d,i,k]) for k in ("H","end")}
                    gain = contrast(pred,y)
                    per_pair.append(gain)
                    writer.writerow((d,i,delta/10,len(y),y.sum(),format(gain,".17g")))
                means[d][delta] = np.mean(per_pair)
            print("shift",delta/10,*(f"{means[d][delta]:.9f}" for d in DIRECTIONS),flush=True)
    ok = True
    for d in DIRECTIONS:
        control = [means[d][offset] for offset in OFFSETS]
        beaten = sum(means[d][0] > x for x in control)
        print("offsets beaten, min, max", d, beaten, min(control), max(control))
        ok &= beaten >= 38
    return ok


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("private",type=Path)
    parser.add_argument("--input",type=Path,default=DEFAULT)
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("enable assertions")
    check_synthetic()
    source = load(args.input)
    args.private.mkdir(exist_ok=False)
    streams = []
    for (pair, setting, target), b in source.items():
        a = source[pair,setting,3-target]
        stream = Stream((pair,setting,target),a,b,coverage(a,b))
        truncation(a,b,stream)
        streams.append(stream)
    actual = gather(streams)
    print("Synthetic grid, gradients and feature truncation passed", flush=True)
    export_rows(args.private/"rows.csv.gz",stack(list(actual.values())))
    fitted = primary(actual,args.private)
    base, viable = main_scores(actual,fitted)
    control = shifts(streams,fitted,args.private)
    print("prediction:",("passes" if base and control else "fails") if viable else "withheld")
    print("Independent key and score comparison required before interpretation.")


if __name__=="__main__":
    main()
