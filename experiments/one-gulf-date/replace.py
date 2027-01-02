"""Minimum number of selected control replacements needed to erase the raw sign."""
from decimal import Decimal
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp, linprog

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit import parent, solve
from gulf_inputs import inputs


def unit(row):
    value = Decimal(row['after'])*100000
    assert value == int(value)
    return int(value)


def compare(rows):
    ban = {r['day'] for r, _ in rows}
    base = {i: e[0] for i, e in solve(rows, 'day', ban)}
    assert len(base) == len(rows)
    edges = [(i, s) for i, (_, options) in enumerate(rows) for s, *_ in options if s['day'] not in ban]
    days = sorted({s['day'] for _, s in edges})
    c = np.array([int(base[i]['line'] != s['line']) for i, s in edges])
    y = np.array([unit(rows[i][0])-unit(s) for i, s in edges])
    call = np.array([[i == j for i, _ in edges] for j in range(len(rows))], float)
    date = np.array([[s['day'] == d for _, s in edges] for d in days], float)

    def fit(cost, limit):
        out = milp(cost, integrality=np.ones(len(c)), bounds=Bounds(0, 1),
                   constraints=[LinearConstraint(call, 1, 1),
                                LinearConstraint(date, 0, 1), limit],
                   options={'mip_rel_gap': 0})
        assert out.success
        chosen = np.rint(out.x).astype(int)
        assert all(call @ chosen == 1) and all(date @ chosen <= 1)
        return chosen

    selected = fit(c, LinearConstraint(y, -np.inf, 0))
    count = int(c @ selected)
    assert y @ selected <= 0 and count > 0
    raw = sum(unit(rows[i][0])-unit(s) for i, s in base.items())
    gains = sorted([max(unit(s) for j, s in edges if i == j)-unit(old)
                    for i, old in base.items()], reverse=True)
    relaxed = next(k for k in range(len(gains)+1) if sum(gains[:k]) >= raw)
    assert relaxed <= count
    fewer = fit(y, LinearConstraint(c, 0, count-1))
    assert y @ fewer > 0 and c @ fewer <= count-1
    # A certificate independent of integer branch-and-bound. Penalize each
    # use of a date, and each replacement. Relax both caps for the per-call
    # minimizations, then subtract the most those penalties can have cost.
    lp = linprog(y, A_ub=np.vstack([date, c]), b_ub=[1]*len(days)+[count-1],
                 A_eq=call, b_eq=np.ones(len(rows)), bounds=(0, None))
    assert lp.success
    prices = np.maximum(0, np.rint(-lp.ineqlin.marginals).astype(int))
    price = dict(zip(days, map(int, prices[:-1])))
    penalty = int(prices[-1])
    lower = sum(min(int(y[j]) + price[s['day']] + penalty*int(c[j])
                    for j, (i, s) in enumerate(edges) if i == k)
                for k in range(len(rows))) - sum(price.values()) - penalty*(count-1)
    assert 0 < lower <= y @ fewer
    print('one-short integer lower bound, penalty, nonzero day prices:', lower, penalty,
          {d: p for d, p in price.items() if p})
    shown = np.flatnonzero(c * selected)
    changed = {rows[edges[j][0]][0]['day'] for j in shown}
    print('minimum, relaxed, affected case dates in witness:', count, relaxed, len(changed))
    print('units of .00001, summed over cases. Original, best one short, witness:',
          raw, y @ fewer, y @ selected)
    print('case line, old pool line, new pool line, gain')
    for j in shown:
        i, s = edges[j]
        print(rows[i][0]['line'], base[i]['line'], s['line'], unit(s)-unit(base[i]))


if __name__ == '__main__':
    for name, panel in parent(inputs()).items():
        print(name)
        compare(panel)
