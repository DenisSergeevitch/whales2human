"""Find certificates using a relaxation. All reported bounds are checked over integers."""
import numpy as np
from scipy.optimize import linprog, milp, Bounds, LinearConstraint
from scipy.sparse import csr_matrix
from joint import bound, problem, witness, samples, V, E, cut_rows, pack, validate, depth
from itertools import product
from pathlib import Path
import json
import sys


def arrays(n, count, cons):
    rr, cc, vv = [], [], []
    for i, (_, add, sub) in enumerate(cons):
        for j in add+sub:
            rr.append(i)
            cc.append(j)
            vv.append(1 if j in add else -1)
    mat = csr_matrix((vv, (rr, cc)), shape=(len(cons), 2*n), dtype=float)
    rhs = np.array([b for b, _, _ in cons], dtype=float)
    obj = np.r_[-np.ones(n), np.zeros(n)]
    caps = np.r_[np.ones(n), np.full(n, float(count))]
    return mat, rhs, obj, caps


def optimize(a, b, rate, err, count, pool, limit=500):
    cells, cons = problem(a, b, rate, err, count, pool)
    n = len(cells)
    mat, rhs, obj, caps = arrays(n, count, cons)
    lp = linprog(obj, mat, rhs, bounds=np.c_[caps*0, caps], method='highs-ds')
    assert lp.success
    dual = [(r, round(-float(value)*10**6)) for r, value in enumerate(lp.ineqlin.marginals)
            if value < -0.0000005]
    upper = bound(n, count, cons, dual)
    x = lp.x[:n]
    if max(abs(x-np.rint(x))) > 1e-6:
        res = milp(obj, integrality=-obj, bounds=Bounds(caps*0, caps),
                   constraints=LinearConstraint(mat, -np.inf, rhs),
                   options={'node_limit':limit, 'mip_rel_gap':0.0})
        x = res.x[:n] if res.x is not None else np.zeros(n)
    chosen = [cells[i] for i, val in enumerate(x) if val > 0.5]
    groups = witness(a, b, rate, err, count, chosen)
    assert len(chosen) <= upper
    print('candidates constraints dual lower upper', n, len(cons), len(dual), len(chosen), upper, flush=True)
    return groups, upper, dual


def seeds(a, b, depths, k=1):
    rows = [[] for _ in a]
    cols = [[] for _ in b]
    for (i,j), score in depths.items():
        rows[i].append((-score,i,j))
        cols[j].append((-score,i,j))
    return {(i,j) for group in rows+cols for _,i,j in sorted(group)[:k]}


def make(directory):
    out = {}
    for name,a,b,one in samples(directory):
        scores = depth(a,b,V,E)
        # Heuristic only. Favor cells with the longest potential chains.
        pool = seeds(a,b,scores)
        groups, _, _ = optimize(a,b,V,E,2,pool)
        size = validate(a,b,V,E,groups)
        minimum = size+1-one
        full = [c for c, score in scores.items() if score >= minimum]
        cells, cons = problem(a,b,V,E,2,full)
        n = len(cells)
        # Two branching variables were selected from a fractional solution.
        # Explore all four assignments. Their indices refer to the sorted pool.
        split = [1511,1974] if name == '2173_full' else []
        proofs = []
        for bits in product((0,1), repeat=len(split)):
            rows = cons + cut_rows(split, bits)
            mat,rhs,obj,caps = arrays(n,2,rows)
            fit = linprog(obj, mat, rhs, bounds=np.c_[caps*0,caps], method='highs-ipm')
            assert fit.success
            dual = [(r, round(-float(value)*10**6)) for r, value in enumerate(fit.ineqlin.marginals)
                    if value < -0.0000005]
            assert bound(n,2,rows,dual) <= size
            proofs.append(pack(dual))
        assert size < min(len(a),len(b))
        used_a = {i for g in groups for i,j in g}
        used_b = {j for g in groups for i,j in g}
        pool.update((i,j) for i in range(len(a)) for j in range(len(b))
                    if i not in used_a and j not in used_b)
        third, _, _ = optimize(a,b,V,E,3,pool)
        out[name] = dict(two=groups, three=third, split=split, bounds=proofs)
    return out


if __name__ == '__main__':
    Path(sys.argv[2]).write_text(json.dumps(make(sys.argv[1]), separators=(',',':'))+'\n')
