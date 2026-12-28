"""One minute at a time. Run with a pinned visit module, project tree and MAT folders."""
import argparse
from dataclasses import dataclass
import hashlib
import math
from pathlib import Path
import runpy

import numpy as np
from scipy.special import expit

HASH = "55bb1ac9d652581c4ad7bc9be1b94dbdd23b72dc9292f0f0a01078cb2c4060bf"
MODELS = ("constant", "direct", "conditional")
EXCLUDE = ("115a", "115b", "133b", "134a")


@dataclass(frozen=True)
class Case:
    tag: str
    start: int
    day: str
    block: str
    group: str
    x: tuple
    complete: bool
    interval: int  # 1..6 at confirmation, 7 if none observed in the minute


def online(y):
    """Separate pass with no future eligibility check or precomputed signal."""
    shallow = deep = 0
    start = None
    seen = {}
    for t, z in enumerate(y.tolist(), 1):
        if not math.isfinite(z):
            shallow = deep = 0
            start = None
            continue
        shallow = shallow+1 if z <= 5 else 0
        deep = deep+1 if z > 10 else 0
        if deep == 5:
            start = None
        if start is None and shallow == 5:
            start, signal = t-5, False
        if start is not None and start not in seen:
            if z-y[t-4] >= 1.5 and min(np.diff(y[t-4:t])) >= .2:
                signal = True
            if not signal and shallow >= 60 and np.ptp(y[t-10:t]) <= 1:
                seen[start] = t
    return seen


def cases(module, root, folders):
    if hashlib.sha256(module.read_text(encoding="utf8").encode()).hexdigest() != HASH:
        raise ValueError("Wrong visit module")
    lib = runpy.run_path(str(module))
    files, wear, faults = lib["metadata"](root)
    blocks, groups = lib["groups"](root, files)
    rows = []
    for tag, (name, digest) in sorted(files.items()):
        path, = [f / name for f in folders if (f / name).exists()]
        lib["check"](path, digest)
        y, _ = lib["seconds"](path, tag, wear, faults)
        first = online(y)
        visits = [v for v in lib["visits"](tag, y) if len(v.times)]
        assert first == {v.start: v.times[0] for v in visits}
        for v in visits:
            t = first[v.start]
            past = y[t-60:t]
            x = (math.log((t-v.start)/60), int(v.left), past[-1]/5,
                 past[-1]-past[-6], np.ptp(past))
            complete = t+60 <= len(y) and np.isfinite(y[t:t+60]).all()
            interval = 7
            if v.signal is not None and v.signal <= t+60:
                interval = (v.signal-t+9)//10
            rows.append(Case(tag, v.start, str(lib["date"](tag)), blocks[tag],
                             groups[tag], x, bool(complete), interval))
    assert len(rows) == 254 and min(c.interval for c in rows) > 1
    return rows


def design(cases, hazard):
    xx, yy = [], []
    for c in cases:
        if hazard:
            for j in range(1, min(6, c.interval)+1):
                xx.append((1, *c.x, (j-3.5)/2.5))
                yy.append(c.interval == j)
        else:
            xx.append((1, *c.x))
            yy.append(c.interval <= 6)
    return np.array(xx), np.array(yy, float)


def fit(train, hazard):
    x, y = design(train, hazard)
    w = np.ones(len(y)+1)
    w[-1] = 6 if hazard else 1
    y = np.r_[y, 1 - .5**(1/w[-1])]
    x = np.vstack([x, np.eye(x.shape[1])[0]])
    ridge = np.eye(x.shape[1])
    ridge[0, 0] = 0
    b = np.zeros(x.shape[1])
    for _ in range(50):
        p = expit(x @ b)
        g = x.T @ (w*(p-y)) + ridge @ b
        if abs(g).max() < 1e-9:
            return b
        h = (x.T*(w*p*(1-p))) @ x + ridge
        b -= np.linalg.solve(h, g)
    raise RuntimeError("Logistic fit did not converge")


def cumulative(q):
    p = 1 - np.cumprod(1-q, axis=1)
    assert np.all(np.diff(p, axis=1) >= 0) and p.min() >= 0 and p.max() <= 1
    return p


def predict(rows, purge=False):
    cache = {}
    for c in rows:
        key = (c.tag, c.start)
        if cache.setdefault(key, c) != c:
            raise ValueError("Inconsistent duplicate")
    pool = [cache[k] for k in sorted(cache)]
    out = {}
    for block in sorted({c.block for c in pool}):
        test = [c for c in pool if c.block == block]
        omit = {c.group for c in test} if purge else set()
        train = [c for c in pool if c.complete and c.block != block and c.group not in omit]
        if not train:
            raise ValueError("ABSTAIN, empty training fold")
        direct, hazard = (fit(train, h) for h in (False, True))
        test_x = np.array([(1, *c.x) for c in test])
        intercepts = test_x @ hazard[:-1]
        q = expit(intercepts[:, None] + hazard[-1]*(np.arange(1, 7)-3.5)/2.5)
        curve = cumulative(q)
        const = (sum(c.interval <= 6 for c in train)+.5)/(len(train)+1)
        for c, d, risk in zip(test, expit(test_x @ direct), curve):
            out[c] = (const, d, risk[-1], risk[0])
    return out


def fmt(values):
    return " ".join(f"{v:.7f}" for v in values)


def score(label, forecasts):
    rows = [c for c in forecasts if c.complete]
    observed = np.array([c.interval <= 6 for c in rows], int)
    dates = np.array([c.day for c in rows])
    p = np.array([forecasts[c][:3] for c in rows])
    absent = [c for c in forecasts if not c.complete]
    low = sum(c.interval <= 6 for c in forecasts)
    print("\n", label, sep="")
    print("visits", len(forecasts), "complete", len(rows), "excluded", len(absent),
          "known positives excluded", low-sum(observed),
          "event bounds", low, low+sum(c.interval > 6 for c in absent))
    print("ten-second events over all decisions", sum(c.interval == 1 for c in forecasts),
          "expected", f"{sum(v[3] for v in forecasts.values()):.7f}")
    print("date n events | expected | expected-observed | Brier")
    by_day = {}
    def line(name, use):
        loss = np.mean((p[use]-observed[use, None])**2, axis=0)
        count = p[use].sum(axis=0)
        n = observed[use].sum()
        print(name, use.sum(), n, "|", fmt(count), "|", fmt(count-n), "|", fmt(loss))
        return loss
    for d in sorted(set(dates)):
        by_day[d] = line(d, dates == d)
    line("pooled", np.ones(len(rows), bool))
    print("reliability model from to n predicted observed")
    for k, name in enumerate(MODELS):
        for lo, hi in ((0, .05), (.05, .20), (.20, 1)):
            use = (p[:, k] >= lo) & ((p[:, k] < hi) | (hi == 1))
            if use.any():
                print(name, lo, hi, use.sum(), fmt([p[use, k].mean(), observed[use].mean()]))
    print("equal-date Brier omitting block")
    groups = {c.day: c.block for c in rows}
    better = []
    for drop in ["none"] + sorted(set(groups.values())):
        m = np.mean([v for d, v in by_day.items() if groups[d] != drop], axis=0)
        print(drop, fmt(m))
        better.append(m[2] < min(m[:2]))
    err = abs(p.sum(axis=0)-observed.sum())
    support = len({c.block for c in rows if c.interval <= 6})
    print("event blocks", support, "wins", sum(better), "/", len(better),
          "conditional count error no larger than direct", bool(err[2] <= err[1]))
    if support < 2:
        return "ABSTAIN"
    return "PASS" if all(better) and err[2] <= err[1] else "FAIL"


def controls(rows, original):
    for q in (0, .1, .5, 1):
        assert abs(cumulative(np.full((1, 6), q))[0, -1] - (1-(1-q)**6)) < 1e-14
    extra = sorted(rows, key=lambda c: (c.tag, c.start))[::2]
    doubled = predict(rows + extra)
    assert doubled.keys() == original.keys()
    error = max(abs(a-b) for c in original for a, b in zip(original[c], doubled[c]))
    assert error <= 1e-9
    print("\nduplicate controls, maximum absolute change after refit", error)
    for name, subset in [("unique", rows), ("raw copies", rows + extra)]:
        scored = [c for c in subset if c.complete]
        naive = np.array([original[c][:3] for c in scored]).sum(axis=0)
        print(name, "complete rows", len(scored), "expected", fmt(naive))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--visits", type=Path, required=True, help="Pinned visit audit check.py")
    parser.add_argument("root", type=Path, help="Pinned repository tables")
    parser.add_argument("folders", nargs="+", type=Path, help="S06 prh files")
    args = parser.parse_args()
    pool = cases(args.visits, args.root, args.folders)
    subset = [r for r in pool if not r.tag.endswith(EXCLUDE)]
    assert len(subset) == 239
    print("column order", *MODELS)
    forecasts = predict(pool)
    verdict = score("primary", forecasts)
    score("remove possible wearer overlaps", predict(pool, purge=True))
    score("onset-control subset", predict(subset))
    controls(pool, forecasts)
    print("primary", verdict)
