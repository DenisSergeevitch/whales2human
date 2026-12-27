"""Common grid minimax problem. Python 3.11+, NumPy, SciPy with milp.
The optimizer only suggests certificates. All bounds use integer checks.
"""
import argparse
from pathlib import Path
from runpy import run_path

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linprog, milp

base = run_path(str(Path(__file__).with_name("grid-check.py")))


def matrix(cuts, groups, omit):
    phase = {p:i for i,p in enumerate(cuts + [base["H"]])}
    n = len(cuts)
    votes = np.zeros((2,n+1,len(groups)), dtype=np.int64)
    for col, spans in enumerate(groups):
        for day, label, a, b in spans:
            if day != omit:
                votes[label,phase[a],col] += 1
                votes[label,phase[b],col] -= 1
    end, cont = votes[:,:n,:].cumsum(axis=1)
    widths = np.diff(np.array([int(p*10**16) for p in phase], dtype=np.int64))
    return cont.sum(axis=1), end-cont, widths


def solve(b, a, widths, seconds, verbose=False):
    vote = (widths @ a < 0).astype(np.int64)
    free = (a.min(axis=0)<0) & (a.max(axis=0)>0)
    offset = b + a[:,~free] @ vote[~free]
    x = a[:,free]
    change = np.r_[True, (np.diff(offset)!=0) | np.any(np.diff(x,axis=0)!=0,axis=1)]
    x, offset = x[change], offset[change]
    if not x.shape[1]:
        return int(offset.max()), int(offset.max()), 0, 0
    m, k = x.shape
    def certificate(matrix, constant):
        lp = linprog(np.r_[np.zeros(matrix.shape[1]),1], np.column_stack((matrix,-np.ones(m))), -constant,
                     bounds=[(0,1)]*matrix.shape[1]+[(None,None)], method="highs")
        if not lp.success:
            raise ValueError(lp.message)
        weights = np.maximum(0,np.rint(-lp.ineqlin.marginals*10**9)).astype(np.int64)
        total = int(weights.sum())
        assert 0 < total < 2*10**9
        # Even 2e9 times the full roster size stays within int64.
        lower = -(-(int(weights @ constant) + int(np.minimum(0,weights @ matrix).sum()))//total)

        return lower, lp

    def refine(matrix, constant, bound, fit, goal, left):
        if bound >= goal or left == 0 or not matrix.shape[1]:
            return bound
        j = np.argmin(abs(fit.x[:-1]-.5))
        reduced = np.delete(matrix, j, axis=1)
        children = []
        for choice in (0,1):
            base_loss = constant + choice*matrix[:,j]
            sub, solution = certificate(reduced, base_loss)
            children.append(refine(reduced, base_loss, sub, solution, goal, left-1))
        return max(bound, min(children))

    lower, lp = certificate(x, offset)
    def worst(trial):
        y = vote.copy()
        y[free] = np.rint(trial).astype(np.int64)
        assert np.isin(y,[0,1]).all()
        return int((b + a @ y).max())

    upper = min(worst(vote[free]), worst(lp.x[:k]))
    if verbose:
        print("constraints", m, "keys", k, "LP", lp.fun, "initial", lower, upper, flush=True)
    for target in range(lower,upper):
        if target >= upper:
            break
        sol = milp(np.zeros(k), integrality=np.ones(k), bounds=Bounds(0,1),
                   constraints=LinearConstraint(x, -np.inf, target-offset),
                   options={"time_limit": seconds})
        if sol.x is not None:
            upper = min(upper, worst(sol.x))
        if verbose:
            print("target", target, sol.message, "upper", upper, flush=True)
    if lower < upper:
        lower = refine(x, offset, lower, lp, upper, 8)
    assert lower <= upper
    return lower, upper, m, k


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("R")
    parser.add_argument("D")
    parser.add_argument("--case", type=int)
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()
    pairs = base["read"]("tools/coda-pairs.csv",base["P"])
    job = 0
    for source, label in zip("RD", ("S19A","dialogues")):
        skip = {int(p["click_twice"] or max(int(p["line"]), int(p["other_line"])))
                for p in pairs if p["table"] == label}
        rows = list(base["records"](base["read"](getattr(args,source),base[source]),skip,source))
        for clock in [True, False]:
            cuts, groups = base["spans"](rows,clock)
            for omit in [None] + (sorted({r[0] for r in rows}) if source=="R" else []):
                if args.case in (None,job):
                    values = solve(*matrix(cuts, groups, omit), 300, args.verbose)
                    print(job, source, "recording" if clock else "onset", omit or "all", *values, flush=True)
                job += 1


if __name__ == "__main__":
    main()
