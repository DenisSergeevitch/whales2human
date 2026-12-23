"""T-1410. Reject catalogue predictions without two matching dates."""
import hashlib
from pathlib import Path
import runpy
import sys

import numpy as np

source = Path(sys.argv[4])
if hashlib.sha256(source.read_bytes()).hexdigest() != (
        "115013dee296b314b8eedde949dc33a1e3a045ec074d0a4ad2da214b4a2f69f1"):
    raise ValueError("Use the pinned T-1407 replay")
u = runpy.run_path(str(source))
p, g = u["p"], u["g"]
days, y, keep = p["days"], p["y"], p["keep"]
rows = np.array(list(u["trials"](np.c_[g["rhythm"], p["profile"]])), dtype=object)
intact = rows[:, 1] == "intact"
assert list(u["counts"](rows[intact], 0)[[2, 3]]) == [190, 142]
rows = rows[~intact]
assert list(u["counts"](rows)) == [190, 39, 393, 124, 2]
date, hidden, actual, pred, prob = rows.T
out = actual == hidden
hit = actual == pred
old = prob >= .90


def gate(features):
    length = np.linalg.norm(features, axis=1)
    unit = features / np.where(length > 0, length, 1)[:, None]
    sim = unit @ unit.T
    result = np.zeros(len(rows), bool)
    unsupported = np.zeros(len(rows), bool)
    for d, h in sorted(set(zip(date, hidden))):
        train = (days != d) & (y != h) & (length > 0)
        fold = (date == d) & (hidden == h)
        query = (days == d) & keep
        assert np.array_equal(actual[fold], y[query])
        rival = np.full(len(y), -np.inf)
        candidate = np.full(len(y), -np.inf)
        for label in sorted(set(y[train])):
            refs = train & (y == label)
            best = []
            for day in sorted(set(days[refs])):
                scores = sim[:, refs & (days == day)].max(axis=1)
                scores[days == day] = -np.inf
                best.append(scores)
            if len(best) < 2:
                continue
            second = np.sort(best, axis=0)[-2]
            mask = train & (y != label)
            rival[mask] = np.maximum(rival[mask], second[mask])
            take = np.flatnonzero(query)[pred[fold] == label]
            candidate[take] = second[take]
        finite = np.sort(rival[np.isfinite(rival)])
        cut = finite[(9*len(finite)-1)//10] if len(finite) else np.inf
        candidate[length == 0] = -np.inf
        result[fold] = candidate[query] > cut
        unsupported[fold] = ~np.isfinite(candidate[query])
        print("cut", d, h, len(finite), cut)
    return result, unsupported


def report(label, issue, missing):
    def counts(mask):
        return [int(np.sum(mask & v)) for v in (
            out, out & issue, ~out, hit & issue, ~out & ~hit & issue,
            ~out & ~issue, out & missing, ~out & missing,
            out & old & ~issue, out & ~old & issue,
            ~out & ~hit & old & ~issue, ~out & ~hit & ~old & issue,
            hit & old & ~issue, hit & ~old & issue)]

    print(label, "pooled", counts(np.ones(len(rows), bool)))
    for d in sorted(set(date)):
        n, f, k, r, w = counts(date != d)[:5]
        print(label, d, counts(date == d), "omit", f, sum((date != d) & out & old),
              f/n, r/(r+w) if r+w else np.nan, r/k)
    for h in sorted(set(hidden)):
        print(label, "hidden", h, counts(hidden == h))


report("forced", np.ones(len(rows), bool), np.zeros(len(rows), bool))
report("old", old, np.zeros(len(rows), bool))
for name in ["profile", "early"]:
    report(name, *gate(p[name]))
