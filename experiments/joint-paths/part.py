"""Upper bound from a block of A marks against all B marks, no lag window."""
from pathlib import Path
import sys
from itertools import product
sys.path.insert(0, str(Path(__file__).resolve().parent))
from joint import samples, S, V, E, problem, bound, pack, unpack
from stronger import alternatives


def check(directory, rebuild=False):
    _, a, b, _ = next(row for row in samples(directory) if row[0]=='2173_full')
    path = Path(__file__).with_name('part_weights.txt')
    # Restrict any global matching to its first 92 A indices. It still
    # uses at most three paths, and can use any B index at most once.
    block = a[:92]
    pool = list(product(range(len(block)), range(len(b))))
    cells, rows = problem(block,b,V,E,3,pool)
    rows += alternatives(cells,rows,block,b,S)
    if rebuild:
        from find_joint import arrays, linprog, np
        mat,rhs,obj,caps = arrays(len(cells),3,rows)
        lp = linprog(obj,mat,rhs,bounds=np.c_[caps*0,caps],method='highs-ipm')
        assert lp.success
        weights = [(r,round(-float(w)*10**6)) for r,w in enumerate(lp.ineqlin.marginals)
                   if w < -0.0000005]
        path.write_text(pack(weights)+'\n')
    top = bound(len(cells),3,rows,unpack(path.read_text()))
    rest = len(a)-len(block)
    print('first A all B cells rows upper rest total',len(block),len(b),
          len(cells),len(rows),top,rest,top+rest)


if __name__ == '__main__':
    check(sys.argv[1], '--build' in sys.argv)
