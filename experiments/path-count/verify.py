"""Cross-check exact weights, assignments, optima and every shift interval."""
from contextlib import redirect_stdout
from decimal import Decimal as D
from io import StringIO
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check as c
import graph as g
import marks as m


def verify(root):
    raw = m.raw(root)
    thresholds = weights = controls = shifts = 0
    for radius, minimum in [(1, 1), (10, 1), (1, 3)]:
        main = radius == minimum == 1
        with redirect_stdout(StringIO()):
            other = dict(m.sample(raw, radius, minimum))
        for a, rows in c.paired(root, radius, minimum):
            xy = other[a]
            assert list(xy) == list(rows)
            for i in rows:
                assert [(t*m.S, b*m.S) for t, b in rows[i]] == xy[i]
            for v in ([0, 1, 6, 12] if main else [6]):
                r = D(v)/1000
                w = c.limits(rows, r)
                for extra in (False, True):
                    hard = c.overlaps(rows) if extra else set()
                    costs = g.weights(xy, v, extra)
                    assert all(D(x)/m.DEN == (c.INF if z in hard else w[z]) for z, x in costs.items())
                    weights += len(costs)
                    original = c.optima(rows, w, hard)
                    limits = [g.floor(costs)]+[g.minimum(costs, k) for k in (1, 2, 3)]
                    assert original == tuple(D(x)/m.DEN for x in limits)
                    thresholds += 1
                    for e in ([D(0), D('.05'), D('.5'), D(1)] if main else [D('.5')]):
                        tol = int(m.DEN*e)
                        edges = hard | {(i, j) for (i, j), wt in w.items() if i != j and wt > e}
                        n, lab = c.binary(rows, edges, range(a, a+4)) if original[0] <= e else (0, 'internal')
                        ss = g.status(costs, tol, a)
                        assert ss.startswith(f'edges {len(edges)} ')
                        if n:
                            assert ss.endswith(f'count {n} quartet {lab}')
                        elif original[0] > e:
                            assert ss.endswith('internal')
                        else:
                            assert 'odd' in ss
                        controls += 1
                        if a == 2173 and main and not extra:
                            for q in (2184, 2193):
                                top = g.shifted(costs, xy, q, tol, v)
                                other_set = c.shifts(rows, w, r, e, q)
                                if top in ('internal', 'empty'):
                                    assert other_set == 'empty'
                                else:
                                    def read(x):
                                        return [tuple(map(D, z[1:-1].split(','))) for z in x]
                                    assert read(top.split(' U ')) == read(other_set.split())
                                shifts += 1
    print('matched weights, threshold sets, budgets, shift sets', weights, thresholds, controls, shifts)


if __name__ == '__main__':
    verify(Path(sys.argv[1]))
