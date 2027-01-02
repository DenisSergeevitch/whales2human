"""Post hoc numerical check using private real-clock forecasts and design rows.

OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -I experiments/finish-clock/refit.py PRIVATE_DIR
"""
import csv
import gzip
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np
from scipy.linalg import solve
from scipy.sparse import csr_matrix, hstack
from scipy.special import expit


RULES = ("H", "mid", "end", "late")
TESTS = ("together", "out")
CATEGORICAL = ("a10", "d20", "kindA", "ageB", "ageA", "kindB", "A10", "A30", "B10", "B30")
MEASURES = (*RULES, "end-H", "end-mid", "end-late")


def read(folder):
    def key(r):
        return r["pair"], r["setting"], r["target"], r["tick"]

    saved = {}
    with gzip.open(folder/"pred.csv.gz", "rt", newline="") as f:
        for r in csv.DictReader(f):
            k = key(r)
            if k in saved:
                raise ValueError("repeated key")
            saved[k] = tuple(float(r[m]) for m in RULES)
    blocks = defaultdict(list)
    with gzip.open(folder/"rows.csv.gz", "rt", newline="") as f:
        for r in csv.DictReader(f):
            direction = "together" if r["setting"] == "together" else "out"
            blocks[direction, int(r["pair"])].append((
                float(r["a"]), float(r["d"]), int(r["y"]),
                *(int(r[m]) for m in RULES[1:]), *saved.pop(key(r)),
                *(r[name] for name in CATEGORICAL)))
    if saved or set(blocks) != {(s, i) for s in TESTS for i in range(1,11)}:
        raise ValueError("incomplete export")
    return blocks


def prepare(train, test):
    # Learn only the categories present in the nine training pairs.
    nt = len(train)
    all_rows = train + test
    numeric = np.asarray([r[:10] for r in all_rows], dtype=float)
    ind = [csr_matrix(np.column_stack((np.ones(len(all_rows)), numeric[:, :2])))]
    for j in range(10, 10 + len(CATEGORICAL)):
        levels = dict.fromkeys(r[j] for r in train)
        index = {name: i for i, name in enumerate(levels)}
        col = np.fromiter((index.get(r[j], -1) for r in all_rows), dtype=int)
        keep = np.flatnonzero(col >= 0)
        ind.append(csr_matrix((np.ones(len(keep)), (keep, col[keep])),
                              shape=(len(all_rows), len(index))))
    return hstack(ind, format="csr"), numeric[:, 2], numeric[:, 3:6], numeric[nt:, 6:10]


def newton(x, y):
    """Direct penalized information solves, starting at zero each time."""
    beta = np.zeros(x.shape[1])
    penalty = np.eye(x.shape[1])
    penalty[0, 0] = 0
    halves = 0
    for iteration in range(101):
        eta = x @ beta
        p = expit(eta)
        grad = x.T @ (p-y)
        grad[1:] += beta[1:]
        err = np.max(np.abs(grad))
        if err < 1e-8:
            return beta, iteration, halves, err
        if iteration == 100:
            break
        w = p*(1-p)
        weighted = x.copy()
        weighted.data *= np.repeat(w, np.diff(x.indptr))
        info = (x.T @ weighted).toarray() + penalty
        update = solve(info, -grad, assume_a="pos")
        change = x @ update
        # log(1+exp(eta+h))-log(1+exp(eta)) = log1p(p*expm1(h)).
        for exponent in range(50):
            step = 2.**(-exponent)
            h = step*change
            if np.max(np.abs(h)) < 30:
                delta = np.log1p(p*np.expm1(h)) - y*h
            else:
                delta = np.logaddexp(0.,eta+h) - np.logaddexp(0.,eta) - y*h
            shift = step*update[1:]
            diff = delta.sum() + shift @ (beta[1:] + 0.5*shift)
            if diff <= 0:
                beta += step*update
                halves += exponent
                break
        else:
            raise RuntimeError("no monotone step")
    raise RuntimeError("did not reach the planned gradient tolerance")


def summaries(logits, y):
    score = -np.logaddexp(0., (1-2*y[:,None])*logits).mean(axis=0)*1000/np.log(2)
    return np.r_[score, score[2]-score[[0,1,3]]]


def compare(label, first, second):
    changed = (np.sign(first) != np.sign(second))
    print(label, "sign changes", int(changed.sum()), "of", changed.size)
    for i, j in zip(*np.where(changed)):
        print(" changed", i+1, MEASURES[j], first[i,j], second[i,j])
    print(label, "maximum absolute changes", *[f"{v:.10g}" for v in
                                               np.max(abs(first-second), axis=0)])


def main(folder):
    blocks = read(folder)
    gradients = []
    solves = []
    reductions = 0
    print("units: bits per 1000 landmarks")
    print("columns", *MEASURES)
    for d in TESTS:
        old, fresh = [], []
        for i in range(1,11):
            train = [r for (s,j), group in sorted(blocks.items())
                     if s != d and j != i for r in group]
            test = blocks[d,i]
            nt = len(train)
            base, response, timing, previous = prepare(train, test)
            fitted = []
            for k in range(4):
                x = base if k == 0 else hstack((base, timing[:, [k-1]]), format="csr")
                beta, steps, halves, err = newton(x[:nt], response[:nt])
                fitted.append(x[nt:] @ beta)
                gradients.append(err)
                solves.append(steps)
                reductions += halves
            old.append(summaries(previous, response[nt:]))
            fresh.append(summaries(np.column_stack(fitted), response[nt:]))
            print(d, i, "max gradient", f"{max(gradients[-4:]):.7g}",
                  "refit", *[f"{v:.9f}" for v in fresh[-1]], flush=True)
        old, fresh = np.array(old), np.array(fresh)
        print(d, "primary means", *[f"{x:.10f}" for x in old.mean(axis=0)])
        print(d, "Newton means", *[f"{x:.10f}" for x in fresh.mean(axis=0)])
        compare("pair", old, fresh)
        compare("mean", old.mean(axis=0, keepdims=True), fresh.mean(axis=0, keepdims=True))
        omitted = [(v.sum(axis=0)-v)/9 for v in (old, fresh)]
        compare("omission", *omitted)
        print("Newton omission minima", *[f"{x:.10f}" for x in omitted[1].min(axis=0)])
        print("Newton omission maxima", *[f"{x:.10f}" for x in omitted[1].max(axis=0)])
    print("models",len(solves),"steps",min(solves),max(solves),"halvings",reductions)
    print("largest unscaled absolute gradient", f"{max(gradients):.8g}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
