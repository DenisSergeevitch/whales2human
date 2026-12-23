"""Recount the primary sample backward from B returns and refit with BFGS."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import accumulate
from math import log
from pathlib import Path
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat
from scipy.optimize import minimize
from scipy.special import expit

T = 10_000_000
# Each primary tag identifies exactly one distinct date in the plan.
DAYS = [
    ("14_106a", 30625, ["106b"]), ("14_114b", 23360, ["114a"]),
    ("14_119a", 33440, ["119b"]), ("15_061b", 26800, []),
    ("15_078a", 35570, ["078b", "078c"]), ("15_085a", 34230, []),
    ("15_090a", None, ["090b"]),
]


class Call(NamedTuple):
    line: int
    role: int
    marks: tuple
    gaps: tuple


def identify(path, name):
    manifest = Path(__file__).parents[1] / "inputs.sha256"
    expected = next(h for h, f in map(str.split, manifest.read_text().splitlines()) if f == name)
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(name)
    return path


def examples(csv_file, folder):
    records = defaultdict(list)
    include = {tag for day, _, others in DAYS for tag in [day[3:], *others]}
    with identify(csv_file, "S01/sperm-whale-dialogues.csv").open(newline="") as stream:
        for i, row in enumerate(csv.DictReader(stream), 2):
            if row["REC"][2:6] in include:
                gaps = tuple(round(T * Decimal(row[f"ICI{k}"])) for k in range(1, int(row["nClicks"])))
                times = tuple(accumulate(gaps, initial=round(T * Decimal(row["TsTo"]))))
                records[row["REC"]].append(Call(i, int(row["Whale"]), times, gaps))
    for day, limit, others in DAYS:
        name = f"sw{day}prh10.mat"
        mat = loadmat(identify(folder / name, "S06/" + name), squeeze_me=True,
                      variable_names=["p", "pitch", "fs"])
        assert mat["fs"] == 10
        trace = np.column_stack([mat["p"], mat["pitch"]]).astype(float)
        stop = min(len(trace) * (T // 10), limit*T) if limit else len(trace) * (T // 10)
        rivals = [c.gaps for r in records if r[2:6] in others
                  for c in records[r] if c.role == 1 and c.gaps]

        def disputed(c):
            return any(len(c.gaps) == len(g) and all(abs(x-y) <= 20000 for x, y in zip(c.gaps, g))
                       for g in rivals)

        for rec, calls in sorted(records.items()):
            if rec[2:6] != day[3:]:
                continue
            calls.sort(key=lambda c: (c.marks[0], c.line))
            freq = Counter(c.marks[0] for c in calls)
            for i, y in enumerate(calls):
                if i < 2 or y.role != 1 or y.marks[-1] >= stop:
                    continue
                b, a = calls[i-2:i]
                if b.role != 1 or a.role != 2 or not a.gaps or not b.gaps:
                    continue
                if any(freq[c.marks[0]] != 1 for c in (b, a, y)):
                    continue
                t, issue = a.marks[:2]
                if not T//10 <= y.marks[0]-issue <= 5*T or t-b.marks[0] > 30*T:
                    continue
                # Since all B resumptions disqualify an outcome, test the full B here.
                if b.marks[-1] >= t or disputed(b) or disputed(y):
                    continue
                if any(t-20000 <= m <= issue for c in calls[:i-1] for m in c.marks):
                    continue
                recent = [c for c in calls[:i-1] if c.marks[0] >= t-30*T]
                old = next((c for c in reversed(recent[:-1]) if c.role == 1), None)
                n = len(b.marks)
                changed = old is not None and sum(m <= issue for m in old.marks) != n
                j = t // (T // 10) - 10
                if j < 54:
                    continue
                bins = trace[[range(j-4, j+1), range(j-54, j-49)]]
                if not np.isfinite(bins).all():
                    continue
                now, earlier = np.median(bins, axis=1)
                u, v = log(b.gaps[0]/T), log(a.gaps[0]/T)
                x = [log(n), n == 5, u, log((t-b.marks[0])/T), len(recent), old is not None,
                     changed, *now, *(now-earlier), v, abs(v-u)]
                yield day, (b.line, a.line, y.line), int(len(y.marks) != n), x


def predict(train, y, test, bounded=False):
    if y.min() == y.max():
        return np.full(len(test), y.mean())
    keep = np.ptp(train, axis=0) > 0
    mu, sd = train[:, keep].mean(axis=0), train[:, keep].std(axis=0)

    def design(x):
        return np.column_stack((np.ones(len(x)), (x[:, keep]-mu)/sd))

    x = design(train)

    def objective(w):
        z = x @ w
        penalty = w.copy()
        penalty[0] = 0
        value = (np.logaddexp(0, z)-y*z).sum() + 5*(penalty @ penalty)
        return value, x.T @ (expit(z)-y) + 10*penalty

    if bounded:
        # Post hoc directional check. Last column is the standardized mismatch.
        assert keep[-1]
        bounds = [(None, None)]*(x.shape[1]-1) + [(0, None)]
        result = minimize(objective, np.zeros(x.shape[1]), jac=True, method="L-BFGS-B",
                          bounds=bounds, options={"ftol": 1e-14, "gtol": 1e-9})
        if not result.success:
            raise RuntimeError(result.message)
        return expit(design(test) @ result.x), result.x[-1]
    result = minimize(objective, np.zeros(x.shape[1]), method="BFGS", jac=True,
                      options={"gtol": 1e-9})
    if np.max(abs(result.jac)) > 1e-5:
        raise RuntimeError(result.message)
    return expit(design(test) @ result.x)


if __name__ == "__main__":
    days, ids, outcomes, features = zip(*examples(Path(sys.argv[1]), Path(sys.argv[2])))
    y = np.array(outcomes)
    x = np.array(features, dtype=float)
    gains = []
    for d in sorted(set(days)):
        test = np.array(days) == d
        estimates = np.array([predict(m[~test], y[~test], m[test]) for m in (x[:, :-1], x)])
        constrained, slope = predict(x[~test], y[~test], x[test], bounded=True)
        fitted = predict(x[~test, :-1], y[~test], x[~test, :-1])
        z = x[~test, -1]
        derivative = ((z-z.mean())/z.std()) @ (fitted-y[~test])
        print("constraint", d, "derivative", round(derivative, 6), "slope", slope,
              "loss", np.mean((constrained-y[test])**2),
              "max probability change", max(abs(constrained-estimates[0])))
        for i, p in zip(np.flatnonzero(test), estimates.T):
            print("case", d, *ids[i], y[i], *(f"{v:.9f}" for v in p))
        loss = np.mean((estimates-y[test])**2, axis=1)
        gains.append(loss[0]-loss[1])
        print("fold", d, test.sum(), y[test].sum(), *(f"{v:.9f}" for v in (*loss, gains[-1])))
    print("total", len(y), sum(y), "equal-date gain", f"{np.mean(gains):.9f}")
