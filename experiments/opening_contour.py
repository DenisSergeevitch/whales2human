"""Forecast the tagged whale's next marked opening; see opening-contour-plan.md."""
import argparse
import csv
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import accumulate
from math import copysign, log
from pathlib import Path
from random import Random

import numpy as np

S = 10**9
TOL = 2_000_000
TAGS = dict(zip("106a 114b 119b 061b 078a 085a 090b".split(),
                "2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 2015-03-31".split()))
ALT = {"106a": "106b", "119b": "119a", "078a": "078c", "090b": "090a"}
EXTRA = "2016-04-12"
HASHES = (
    "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
)


@dataclass(frozen=True)
class Coda:
    row: int
    role: int
    tag: str
    t: int
    gaps: tuple

    @property
    def marks(self):
        return tuple(accumulate(self.gaps, initial=self.t))

    @property
    def contour(self):
        a, b = self.gaps[:2]
        return (b - a) / (a + b)

    @property
    def logpace(self):
        return log(sum(self.gaps[:2]) / (2 * S))


@dataclass(frozen=True)
class Case:
    day: str
    rec: str
    role: int
    rows: tuple
    features: tuple
    truth: float


def parse(path, extra):
    if sha256(path.read_bytes()).hexdigest() != HASHES[extra]:
        raise ValueError("Wrong archive version: " + path.name)
    dates = {tag[:3]: date for tag, date in TAGS.items()}
    records, focal = defaultdict(list), defaultdict(list)
    with path.open(newline="", encoding="utf-8-sig") as f:
        for row, v in enumerate(csv.DictReader(f), 2):
            rec = v["REC"]
            tag = rec[2:6]
            if extra and v["Tag"] != "sw103a":
                continue
            day = EXTRA if extra else dates.get(tag[:3])
            if not day:
                continue
            role = int(float(v["Whale"] or 0))
            if extra:
                flag = float(v["Focal"]) if v["Focal"] else -1
                if not ((role == 1 and flag == 1) or (role > 1 and flag == 0)):
                    role = 0  # Keep ambiguous marks in chronological/conflict checks.
            t = round(S * float(v["TsTo"]))
            count = int(float(v["nClicks"]))
            gaps = tuple(round(S * float(v[f"ICI{k}"])) for k in range(1, count))
            if any(g <= 0 for g in gaps):
                role = 0  # Still keep this onset in chronological/conflict checks.
            c = Coda(row, role, tag, t, gaps)
            records[day, rec].append(c)
            if role == 1 and not extra:
                focal[day, len(gaps)].append(c)
    return records, focal


def sample(records, focal, variant):
    days = dict(TAGS)
    if variant == "alternate":
        days = {ALT.get(tag, tag): day for tag, day in days.items()}
    stats = defaultdict(Counter)
    cases = []
    for (day, rec), calls in sorted(records.items()):
        tag = rec[2:6]
        if day != EXTRA and tag not in days:
            continue
        cnt = stats[day]
        calls = sorted(calls, key=lambda c: (c.t, c.row))
        starts = [c.t for c in calls]
        ties = Counter(starts)
        pairs = sorted((t, c.row) for c in calls for t in c.marks)
        marks = [t for t, _ in pairs]
        recent = {}
        cnt["recordings"] += 1
        cnt["codas"] += len(calls)

        def opening(c):
            return len(c.gaps) >= 2 and all(20_000_000 <= g <= 1_500_000_000 for g in c.gaps[:2])

        def collision(c):
            for t in c.marks[:3]:
                lo, hi = bisect_left(marks, t-TOL), bisect_right(marks, t+TOL)
                if any(row != c.row for _, row in pairs[lo:hi]):
                    return True
            return False

        def disputed(c):
            return any(q.tag != c.tag and all(abs(g-h) <= TOL for g, h in zip(q.gaps, c.gaps, strict=True))
                       for q in focal[day, len(c.gaps)])

        for i, a in enumerate(calls):
            older = recent.get(a.role)
            recent[a.role] = a
            if a.role <= 1:
                continue
            cnt["nonfocal_openings"] += 1
            if not i or (p := calls[i-1]).role != 1:
                cnt["no_prior_adjacent_B"] += 1
                continue
            if (older is None or any(not opening(c) for c in (p, a, older))
                    or a.t-older.t > 30*S or a.t-p.t > 30*S
                    or older.marks[2] >= a.t or p.marks[2] >= a.marks[2]):
                cnt["ineligible_history"] += 1
                continue
            at = a.marks[2]
            if (any(ties[c.t] > 1 for c in (p, a, older)) or collision(a)
                    or disputed(p) or any(c.marks[-1] >= a.t for c in calls[:i])):
                cnt["ambiguous_cue_or_history"] += 1
                continue
            cnt["issued"] += 1
            if i+1 == len(calls) or (b := calls[i+1]).role != 1:
                cnt["no_next_adjacent_B"] += 1
                continue
            minimum = S//2 if variant == "strict" else S//10
            if not minimum <= b.t-at <= 5*S or (variant != "overlap" and b.t <= a.marks[-1]):
                cnt["return_timing"] += 1
                continue
            if not opening(b) or ties[b.t] > 1 or collision(b) or disputed(b):
                cnt["ambiguous_or_short_return"] += 1
                continue
            rate = bisect_right(starts, at)-bisect_left(starts, at-10*S)
            f = (p.contour, p.logpace, older.contour, older.logpace, a.logpace, abs(a.contour),
                 log((a.t-p.t)/S), log((a.t-older.t)/S), rate, a.contour)
            cases.append(Case(day, rec, a.role, (older.row, p.row, a.row, b.row), f, b.contour))
            cnt["scored"] += 1
    return cases, stats


def fit(x, y, verify=False):
    mean, sd = x.mean(axis=0), x.std(axis=0)
    sd = np.where(sd < 1e-12, 1., sd)
    z = (x-mean)/sd
    yc = y-y.mean()
    penalty = .1*len(y)
    w = np.linalg.solve(z.T@z+penalty*np.eye(x.shape[1]), z.T@yc)
    if verify:
        # Independent algebra: uncentered response and an explicit
        # unpenalized intercept, using augmented least squares (SVD).
        design = np.column_stack((np.ones(len(y)), z))
        reg = np.pad(penalty**.5*np.eye(x.shape[1]), ((0, 0), (1, 0)))
        chk = np.linalg.lstsq(np.vstack((design, reg)), np.r_[y, np.zeros(x.shape[1])], rcond=None)[0]
        np.testing.assert_allclose(np.r_[y.mean(), w], chk, rtol=1e-9, atol=1e-11)
    return mean, sd, y.mean(), w


def predict(model, rows):
    mean, sd, ymean, w = model
    return ymean + ((rows-mean)/sd)@w


def score(cases, external=None, verify=False):
    x = np.array([c.features for c in cases])
    y = np.array([c.truth for c in cases])
    days = np.array([c.day for c in cases])
    baseline, full, flip, zero, slopes = [np.empty_like(y) for _ in range(5)]
    for day in sorted(set(days)):
        held = days == day
        if external is None:
            train, target = x[~held], y[~held]
        else:
            train = np.array([c.features for c in external])
            target = np.array([c.truth for c in external])
        m0, m1 = fit(train[:, :-1], target, verify), fit(train,target,verify)
        baseline[held] = predict(m0,x[held, :-1])
        full[held] = predict(m1,x[held])
        slopes[held] = m1[-1][-1]/m1[1][-1]
        zero[held] = full[held]-slopes[held]*x[held,-1]
        flip[held] = zero[held]-slopes[held]*x[held,-1]
    errors = np.abs(np.column_stack((x[:,0],baseline,full,flip))-y[:,None])
    return errors, (baseline,full,flip), (days, x[:,-1], y, zero, slopes)


def summary(cases, stats, details, verify, external=None, primary=False):
    for day, counts in sorted(stats.items()):
        print(day, "inventory", " ".join(f"{k}={v}" for k,v in sorted(counts.items())))
    if not cases:
        print("No eligible marked returns")
        return
    errors, preds, (days, cue, truth, zero, slopes) = score(cases, external, verify)
    strata = [np.flatnonzero(days == d) for d in sorted(set(days))]
    weights = np.zeros(len(days))
    cur = []
    for ids in strata:
        weights[ids] = 1/(len(strata)*len(ids))
        m = errors[ids].mean(axis=0)
        cur.append(m[1]-m[2])
        print(days[ids[0]], len(ids), "repeat/base/full/flip", *(f"{v:.6f}" for v in m),
              f"gain={cur[-1]:+.6f}", f"cue_slope={slopes[ids[0]]:+.6f}",
              f"full_worse={sum(errors[ids,2]>errors[ids,1]+1e-10)}")
    mean = weights@errors
    gain = mean[1]-mean[2]
    print("TOTAL", len(cases), "repeat/base/full/flip", *(f"{v:.6f}" for v in mean),
          f"gain={gain:+.6f}")
    if len(strata) > 1 and primary:
        rng = Random(121)
        boot = sorted(sum(rng.choices(cur,k=len(cur)))/len(cur) for _ in range(5000))
        print(f"DATE BOOTSTRAP descriptive [{boot[125]:+.6f},{boot[4874]:+.6f}]")
        for day in sorted(set(days)):
            kept = [c for c in cases if c.day != day]
            e, _, (ds, *_) = score(kept,verify=verify)
            val = np.mean([np.mean((e[:,1]-e[:,2])[ds==d]) for d in sorted(set(ds))])
            print(f"DELETE AND REFIT {day}: {val:+.6f}")
    if primary:
        groups = defaultdict(list)
        for i,c in enumerate(cases):
            groups[c.day,c.rec,c.role].append(i)
        signs = np.sign(cue)
        moving = [np.array(ids) for ids in groups.values()
                  if len({signs[i] for i in ids}) > 1]
        rng = Random(122)
        upper = 0
        for _ in range(499):
            rotated = signs.copy()
            for ids in moving:
                rotated[ids] = np.roll(signs[ids],rng.randrange(len(ids)))
            e = weights@np.abs(zero+slopes*np.abs(cue)*rotated-truth)
            upper += e <= mean[2]+1e-12
        print("SIGN ROTATION",sum(len(ids) for ids in moving),
              "rows in movable strata; add-one upper tail", (upper+1)/500)
    if details:
        for i,c in enumerate(cases):
            print(c.day, c.rec, c.rows, f"cue={cue[i]:+.6f}", f"y={truth[i]:+.6f}",
                  *(f"{p[i]:+.6f}" for p in preds), "worse" if errors[i,2] > errors[i,1]+1e-10 else "")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("s01",type=Path)
    p.add_argument("--s19a",type=Path)
    p.add_argument("--details",action="store_true")
    p.add_argument("--verify",action="store_true")
    args = p.parse_args()
    r,f = parse(args.s01,False)
    primary = None
    for variant in ("primary","strict","overlap","alternate"):
        print("\nRUN",variant)
        cases, stats = sample(r,f,variant)
        if variant == "primary":
            primary = cases
        summary(cases,stats,args.details,args.verify,primary=variant=="primary")
    if args.s19a:
        print("\nRUN one-date S19A transfer")
        rr,ff = parse(args.s19a,True)
        cases,stats = sample(rr,ff,"primary")
        summary(cases,stats,args.details,args.verify,external=primary)


if __name__ == "__main__":
    main()
