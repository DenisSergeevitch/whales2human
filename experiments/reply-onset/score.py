import collections
import csv
import hashlib
import itertools
import math
import sys
from pathlib import Path

import numpy as np
from scipy.special import expit

TAGS = "sw106a sw114b sw119b sw061b sw078a sw085a sw090b".split()
SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
S = 10_000_000
Call = collections.namedtuple("Call", "row tag role start end n gaps clicks")


def ticks(value):
    return round(float(value) * S)


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected pinned S19A")
    groups = collections.defaultdict(list)
    focal = collections.defaultdict(list)
    with path.open() as stream:
        for row, r in enumerate(csv.DictReader(stream), 2):
            tag = r["Tag"]
            if tag[:-1] not in {t[:-1] for t in TAGS}:
                continue
            role = int(r["Whale"])
            assert (role == 1) == bool(float(r["Focal"]))
            start = ticks(r["TsTo"])
            n = int(r["nClicks"])
            gaps = tuple(ticks(r[f"ICI{i}"]) for i in range(1, min(n, 41)))
            clicks = tuple(itertools.accumulate(gaps, initial=start))
            end = clicks[-1] if n <= 41 else start + ticks(r["Duration"])
            call = Call(row, tag, role, start, end, n, gaps, clicks)
            if tag in TAGS:
                groups[tag, r["REC"]].append(call)
            if role == 1:
                focal[tag[:-1], n].append(call)
    disputed = {a.row for calls in focal.values() for a in calls for b in calls
                if a.tag != b.tag and all(abs(x-y) <= S//500 for x, y in zip(a.gaps, b.gaps))}
    return groups, disputed


def opportunities(calls, disputed, counts):
    calls.sort(key=lambda a: (a.start, a.row))
    for a in calls:
        if a.role == 1:
            counts["focal"] += 1
            continue
        if not a.gaps or a.gaps[0] <= 0:
            counts["opening"] += 1
            continue
        t = a.clicks[1] + S//10
        history = [b for b in calls if a.start-30*S <= b.start < a.start]
        prior = [b for b in history if b.role == 1]
        if len(prior) < 2 or a.start-prior[-1].start > 10*S:
            counts["history"] += 1
            continue
        old, last = prior[-2:]
        if any(b.end >= a.start or not b.gaps or b.gaps[0] <= 0 for b in prior[-2:]):
            counts["unfinished_or_invalid"] += 1
            continue
        if "--complete" in sys.argv and any(b.n > 41 for b in prior[-2:]):
            counts["truncated"] += 1
            continue
        if any(b.row in disputed for b in prior[-2:]):
            counts["credit"] += 1
            continue
        if any(b != a and a.start <= b.start <= t for b in calls):
            counts["other_start"] += 1
            continue
        if any(abs(c-d) <= S//500 for b in history for c in b.clicks for d in a.clicks[:2]):
            counts["collision"] += 1
            continue
        if calls[-1].start < t+2*S:
            counts["censored"] += 1
            continue
        counts["scored"] += 1
        outcomes = [b.row for b in calls if t < b.start <= t+2*S and b.role == 1]
        age = (t-last.start)/S
        cycle = (last.start-old.start)/S
        x = [math.log(age), math.log((t-last.end)/S), math.log(cycle),
             abs(math.log(age/cycle)), old.gaps[0], last.gaps[0], a.gaps[0],
             last.end-last.start, len(prior), len(history)-len(prior),
             sum(b.role == a.role for b in history)]
        yield a.tag, a.row, old.row, last.row, outcomes, x, bool(set(outcomes) & disputed)


def cue(x, gap):
    return np.clip((abs(x[4]-gap)-abs(x[5]-gap))/(S/20), -1, 1)


def fit(x, y, train):
    scale = x[train].std(axis=0)
    z = (x-x[train].mean(axis=0))/np.where(scale > 0, scale, 1)
    z = np.column_stack((np.ones(len(x)), z))
    design = z[train]
    w = np.zeros(z.shape[1])
    penalty = np.diag([0]+[10]*x.shape[1])
    for _ in range(50):
        p = expit(design @ w)
        grad = design.T @ (p-y[train]) + penalty @ w
        if np.max(abs(grad)) < 1e-8:
            return z[~train] @ w
        hessian = (design.T * (p*(1-p))) @ design + penalty
        w -= np.linalg.solve(hessian, grad)
    raise ValueError("No convergence")


def main(path):
    groups, disputed = read(path)
    counts = collections.Counter()
    rows, shifts = [], []
    singletons = 0
    for calls in groups.values():
        batch = list(opportunities(calls, disputed, counts))
        singletons += len(batch) == 1
        for i, row in enumerate(batch):
            rows.append(row)
            shifts.append([0, cue(row[5], row[5][6]), cue(row[5], batch[i-1][5][6])])
    print(len(groups), "groups", singletons, "singletons", counts)
    tags, ids, older, latest, hits, features, uncertain = map(list, zip(*rows))
    x = np.array(features)
    y = np.array(list(map(bool, hits)), dtype=int)
    delta = np.array(shifts)
    print("cue sign", collections.Counter(np.sign(delta[:, 1]).astype(int).tolist()))
    print("tag N hits disputed baseline cue rotated gain lower upper errors(base cue rotated)")
    scores = []
    for tag in TAGS:
        test = np.array(tags) == tag
        if not test.any():
            print(tag, 0)
            continue
        hold = test
        if "--wearer" in sys.argv and tag in TAGS[-3:]:
            hold = np.isin(tags, TAGS[-3:])
        logits = fit(x, y, ~hold)[test[hold]]
        p = expit(logits[:, None] + .4*delta[test])
        loss = (p-y[test, None])**2
        gain = loss[:, 0]-loss[:, 1]
        doubts = np.array(uncertain)[test]
        alt = np.where(doubts | (y[test] == 0), gain+2*(1-2*y[test])*(p[:, 1]-p[:, 0]), gain)
        result = [*loss.mean(axis=0), gain.mean(), np.minimum(gain, alt).mean(),
                  np.maximum(gain, alt).mean()]
        scores.append(result)
        wrong = ((p >= .5) != y[test, None]).astype(int)
        print(tag, test.sum(), y[test].sum(), doubts.sum(), *np.round(result, 7), *wrong.sum(axis=0))
        if "--details" in sys.argv:
            for i, prob, err in zip(np.flatnonzero(test), p, wrong):
                print("case", tag, ids[i], older[i], latest[i], hits[i] or "-", y[i],
                      delta[i, 1], *np.round(prob, 8), *err)
    print("means", *np.round(np.mean(scores, axis=0), 8))
    gains = np.array(scores)[:, 3]
    print("sd", gains.std(ddof=1), "deletions", (sum(gains)-gains)/(len(gains)-1))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
