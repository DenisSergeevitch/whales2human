"""Optional derivative relaxation. Float search, rational lower certificate."""
from fractions import Fraction as F
from pathlib import Path
import runpy
import sys

ex = runpy.run_path(str(Path(__file__).with_name('exclude.py')))


def constraints(m, v, a, r):
    # Units: seconds for the independent axis, milliseconds for lag.
    t, y, d = ex['coordinates'](m)
    L, K = (1000*x for x in ex['limits'](v,a))
    center = F(min(y)+max(y),2)
    lag = [(x-center)/d for x in y]
    knots = sorted(set(t))
    idx = {k: 2*i for i,k in enumerate(knots)}
    bound = max(map(abs,lag)) + F(r,2) + L*F(knots[-1]-knots[0],1000*d)
    bounds = [bound, L]*len(knots)
    rows = []

    def two(coeffs, allowance, offset=0, observed=None):
        for sign in (-1,1):
            rows.append(({j: sign*c for j,c in coeffs.items() if c},
                         allowance+sign*offset, observed))

    for i, k in enumerate(knots):
        j = idx[k]
        two({j+1:1},L)
        if not i:
            continue
        h = F(k-knots[i-1],1000*d)
        two({j:1, j-2:-1},L*h)
        two({j+1:1, j-1:-1},K*h)
        for num in range(5):
            q = F(num,4)
            two({j:1,j-2:-1,j-1:-h*q,j+1:-h*(1-q)},
                K*h*h*(q*q+(1-q)**2)/2)
    for i,k in enumerate(t):
        two({idx[k]:1},F(r,2),lag[i],i)
    return rows, bounds


def certify(rows,bounds,weights):
    """Sum nonnegative multiples. Charge residuals at their worst sign."""
    residual = [0]*len(bounds)
    rhs, support = 0, set()
    for i,w in weights:
        assert isinstance(w,int) and w > 0 and 0 <= i < len(rows)
        coeffs,b,obs = rows[i]
        rhs += b*w
        if obs is not None:
            support.add(obs)
        for j,c in coeffs.items():
            residual[j] += c*w
    slack = -rhs-sum(abs(c)*b for c,b in zip(residual,bounds))
    if slack <= 0 or not support:
        raise ValueError('No strict contradiction')
    return tuple(sorted(support)), slack / sum(w for i,w in weights)


def separate(rows,bounds,deleted):
    import numpy as np
    from scipy.optimize import linprog
    from scipy.sparse import coo_matrix
    indices, A, b = [], [], []
    for i,(coeffs,rhs,obs) in enumerate(rows):
        if obs in deleted:
            continue
        j = len(b)
        indices.append(i)
        b.append(float(rhs))
        A.extend((j,k,float(c)) for k,c in coeffs.items())
        if obs is not None:
            A.append((j,len(bounds),-1.))
    ii,jj,values = zip(*A)
    matrix = coo_matrix((values,(ii,jj)),shape=(len(b),len(bounds)+1)).tocsr()
    res = linprog(np.eye(1,len(bounds)+1,len(bounds))[0],matrix,b,
                  bounds=[(None,None)]*len(bounds)+[(0,None)],method='highs',
                  options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9})
    if not res.success:
        raise ValueError(res.message)
    if res.fun < 1e-8:
        return []
    return [(i,w) for i,x in zip(indices,res.ineqlin.marginals)
            if (w:=round(-float(x)*10**12)) > 0]


def run(folder,search):
    import json
    file = Path(__file__).with_name('weights.json')
    book = {} if search else json.loads(file.read_text())
    for bout,(m,_,_) in enumerate(ex['rebuild'](folder),1):
        for v,a in [(5,2),(10,10)]:
            pairs, triples = ex['enumerate_conflicts'](m,v,a)
            for r in (2,4):
                rows,bounds = constraints(m,v,a,r)
                key = f'{bout}-{v}-{r}'
                edges = ex['prune'](pairs[r].keys() | triples[r].keys())
                start = len(ex['solve'](edges)[0])
                if search:
                    book[key] = []
                    while True:
                        deleted = ex['solve'](edges)[0]
                        weights = separate(rows,bounds,set(deleted))
                        if not weights:
                            break
                        support,gap = certify(rows,bounds,weights)
                        assert not set(deleted).intersection(support)
                        edges.add(support)
                        book[key].append(weights)
                else:
                    for weights in book[key]:
                        support,gap = certify(rows,bounds,weights)
                        edges.add(support)
                series = [x[0][::2] for x in m]
                collapsed = ex['collapse'](edges,series)
                lower = len(ex['solve'](edges)[0])
                print('exchange',bout,'V',v,'A',a,'mu',r/4,'cuts',len(book[key]),
                      'mark bound',start,'to',lower,'series bound',len(ex['solve'](collapsed)[0]))
                if lower > start:
                    for w in book[key]:
                        e,gap = certify(rows,bounds,w)
                        print(' support',*(ex['label'](m[i][0]) for i in e),
                              'certified margin',f'{float(gap):.10g}')
    if search:
        file.write_text(json.dumps(book,separators=(',',':'))+'\n')


if __name__=='__main__':
    run(Path(sys.argv[1]),'--search' in sys.argv)
