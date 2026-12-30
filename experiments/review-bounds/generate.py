"""Generate candidate certificates. Run check.py separately to verify them."""
import json
from math import comb, sqrt
from pathlib import Path

import numpy as np
from scipy.optimize import linprog


def proposal(k, tenths, paid, grid, shared=0):
    r = np.linspace(0, tenths/10, grid+1)
    d = (k+1)//2
    phi = np.column_stack([comb(k, i)*(r**i*(1-r)**(k-i) - r**(k-i)*(1-r)**i)
                           for i in range(d)])
    if shared:
        full = np.zeros_like(phi)
        full[:, 0] = 1-2*r
        phi = np.vstack([phi, phi+(shared/100)*(full-phi)])
    # Unknowns are the d free scores, worst sign bias, maximum score magnitude.
    g = sqrt(6/(paid//k)) if paid else 0
    m = len(phi)
    lhs = np.vstack([np.column_stack([s*phi, -np.ones(m), np.zeros(m)])
                     for s in (-1, 1)] +
                    [np.column_stack([s*np.eye(d), np.zeros(d), -np.ones(d)])
                     for s in (-1, 1)])
    rhs = np.r_[-np.ones(m), np.ones(m), np.zeros(2*d)]
    sol = linprog(np.r_[np.zeros(d), 1., g], A_ub=lhs, b_ub=rhs,
                  bounds=[(None, None)]*d+[(0, None)]*2, method='highs-ds',
                  options=dict(primal_feasibility_tolerance=1e-10,
                               dual_feasibility_tolerance=1e-10))
    if not sol.success:
        raise ArithmeticError(sol.message)
    w = sol.ineqlin.marginals[m:2*m] - sol.ineqlin.marginals[:m]
    active = np.flatnonzero(abs(w) > 1e-12)
    if not paid and len(active) != d+1:
        raise ArithmeticError((k, tenths, paid, len(active), 'adjust grid or tolerance'))
    return [tenths, paid, k, grid, [round(float(z)*10**12) for z in sol.x[:d]],
            [[int(j), round(float(w[j])*10**12)] for j in active]]


if __name__ == '__main__':
    rows = [proposal(k, e, budget, 4096)
            for e in (1, 2, 3) for budget in (0, 3000, 12000, 120000, 1200000)
            for k in range(1, 10)]
    p = Path(__file__).with_name('witnesses.json')
    print(len(rows), 'rows for', p.name)
    p.write_text('[\n' + ',\n'.join(json.dumps(row) for row in rows)+'\n]\n',
                 encoding='utf-8', newline='\n')

    stress = [[pct, proposal(k, 2, 120000, 4096, pct)]
              for pct in (0, 1, 5, 10, 25, 50, 100) for k in range(1, 10)]
    p = Path(__file__).with_name('shared.json')
    print(len(stress), 'rows for', p.name)
    p.write_text('[\n' + ',\n'.join(json.dumps(row) for row in stress)+'\n]\n',
                 encoding='utf-8', newline='\n')
