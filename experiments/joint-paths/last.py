"""Tight upper bound for the remaining 500 ms window."""
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from joint import V, E, S, samples, problem, bound, pack, unpack
from stronger import alternatives
from tight import matching


def generate(n, rows):
    from find_joint import arrays, linprog, np
    mat, rhs, obj, caps = arrays(n, 3, rows)
    lp = linprog(obj, mat, rhs, bounds=np.c_[caps*0,caps], method='highs-ipm')
    assert lp.success
    return [(r,round(-float(v)*10**6)) for r,v in enumerate(lp.ineqlin.marginals)
            if v < -0.0000005]


def check(directory, rebuild=False):
    file = Path(__file__).with_name('last.json')
    data = {} if rebuild else json.loads(file.read_text())
    _, a, b, _ = next(row for row in samples(directory) if row[0]=='2173_isolated')
    center = -14496740074*(S//10000)
    pool = [(i,j) for i,x in enumerate(a) for j,y in enumerate(b)
            if abs(y-x-center) <= 500*S]
    assert matching(pool) == 286
    # Any 286-pair matching must use BOTH B indices, hence must use
    # one of them with an A index other than 97.
    for j in (98,99):
        assert matching([z for z in pool if z[1]!=j]) <= 285
    core = [z for z in pool if 38<=z[0]<=80 or 93<=z[0]<=117]
    outside = sorted(set(pool)-set(core))
    remainder = matching(outside)
    assert remainder == 221
    cells, rows = problem(a,b,V,E,3,core)
    rows += alternatives(cells,rows,a,b,S)
    n = len(cells)
    forced = cells.index((97,98))
    for j in (98,99):
        limits = []
        for z, (i,q) in enumerate(cells):
            if q!=j or i==97:
                continue
            # The second round is needed only if the first partner was A97.
            extra = [(-1,[],[forced])] if j==99 else []
            branch = rows+extra+[(-1,[],[z])]
            key = f'{i}_{j}'
            if rebuild:
                data[key] = pack(generate(n,branch))
            limits.append(bound(n,3,branch,unpack(data[key])))
        assert all(q!=j for i,q in outside)
        assert remainder+max(limits) <= 285
        print('B cases core cells core bound remainder total',j,len(limits),n,
              max(limits),remainder,remainder+max(limits))
    if rebuild:
        file.write_text(json.dumps(data, separators=(',',':'))+'\n')


if __name__ == '__main__':
    check(sys.argv[1], '--build' in sys.argv)
