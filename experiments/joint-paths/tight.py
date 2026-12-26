"""Compare path counts with the same measured-lag screen on every path."""
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from joint import samples, problem, bound, pack, unpack, cut_rows, validate, S, V, E

WIDTHS = (10, 25, 100, 500)
HERE = Path(__file__).resolve().parent


def matching(pool):
    """Unweighted bipartite matching by successive augmenting paths."""
    rows, used = {}, {}
    for i, j in pool:
        rows.setdefault(i, []).append(j)

    def augment(i, visited):
        for j in rows[i]:
            if j not in visited:
                visited.add(j)
                if j not in used or augment(used[j], visited):
                    used[j] = i
                    return True
        return False

    for i in rows:
        augment(i, set())
    return len(used)


def certificate(a,b,w,count,pool,earlier):
    from find_joint import optimize, arrays, linprog, np
    cells, cons = problem(a,b,V,E,count,pool)
    n = len(cells)
    if w == 500 and len(a) > 250:
        groups = earlier
    else:
        groups, _, _ = optimize(a,b,V,E,count,pool)
    lower = validate(a,b,V,E,groups)

    def prove(rows, depth):
        mat, rhs, obj, caps = arrays(n,count,rows)
        lp = linprog(obj,mat,rhs,bounds=np.c_[caps*0,caps],method='highs-ipm')
        assert lp.success
        dual = [(r,round(-float(x)*10**6)) for r,x in enumerate(lp.ineqlin.marginals)
                if x < -0.0000005]
        if depth == 0 or bound(n,count,rows,dual) <= lower:
            return pack(dual)
        bit = min(range(n), key=lambda i: abs(lp.x[i]-.5))
        if abs(lp.x[bit]-.5) > .4999:
            return pack(dual)
        return [bit] + [prove(rows+cut_rows([bit],[x]),depth-1) for x in (0,1)]

    return [groups, prove(cons, 4 if n <= 780 else 0)]


def ceiling(n, count, rows, tree):
    if isinstance(tree, str):
        return bound(n, count, rows, unpack(tree))
    assert len(tree) == 3 and 0 <= tree[0] < n
    return max(ceiling(n,count,rows+cut_rows([tree[0]],[x]),tree[1+x]) for x in (0,1))


def audit(directory, rebuild=False):
    saved = json.loads((HERE/'joint.json').read_text())
    file = HERE/'bounds.json'
    cert = {} if rebuild else json.loads(file.read_text())
    for name, a, b, _ in samples(directory):
        c = (-14497664000 if name.startswith('2092') else -14496740074)*(S//10000)
        for key, p in [('two', 2), ('three', 3)]:
            groups = saved[name][key]
            assert len(groups) == p
            n = validate(a, b, V, E, groups)
            ds = [b[j]-a[i]-c for group in groups for i, j in group]
            print(name, key, n, 'range', f'{min(ds)/S:.5f}', f'{max(ds)/S:.5f}',
                  'outside', *(sum(abs(x) > w*S for x in ds) for w in WIDTHS))
        for w in WIDTHS:
            pool = [(i, j) for i, x in enumerate(a) for j, y in enumerate(b)
                    if abs(y-x-c) <= w*S]
            limit = matching(pool)
            values = []
            for count in (2, 3):
                k = f'{name}_{w}_{count}'
                if rebuild:
                    earlier = cert[f'{name}_100_{count}'][0] if w==500 else None
                    cert[k] = certificate(a,b,w,count,pool,earlier)
                groups, packed = cert[k]
                assert len(groups) == count
                assert all(abs(b[j]-a[i]-c) <= w*S for g in groups for i, j in g)
                lower = validate(a, b, V, E, groups)
                cells, cons = problem(a, b, V, E, count, pool)
                upper = min(limit, ceiling(len(cells), count, cons, packed))
                if count == 2:
                    upper = min(upper, sum(map(len, saved[name]['two'])))  # see joint.py
                assert lower <= upper
                values.extend([lower, upper])
            print(name, 'W cells any M2_low high M3_low high', w, len(pool), limit, *values)
    if rebuild:
        file.write_text(json.dumps(cert, separators=(',', ':'))+'\n')


if __name__ == '__main__':
    audit(sys.argv[1], '--build' in sys.argv)
