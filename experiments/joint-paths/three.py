"""Supplementary upper bounds for three paths. Place next to joint.py."""
from stronger import alternatives
from joint import V, E, S, bound, depth, problem, samples, validate, unpack, pack
from pathlib import Path
import json
import sys


def generate(n, rows):
    from find_joint import arrays, linprog, np
    mat, rhs, obj, caps = arrays(n, 3, rows)
    lp = linprog(obj, mat, rhs, bounds=np.c_[caps*0, caps], method='highs-ipm')
    assert lp.success
    return [(r, round(-float(value)*10**6)) for r, value in enumerate(lp.ineqlin.marginals)
            if value < -0.0000005]


def main(directory, rebuild=False):
    root = Path(__file__).parent
    proofs = json.loads((root/'joint.json').read_text())
    for name, a, b, one in samples(directory):
        path = root/f'three_{name}.txt'
        if not path.exists() and not rebuild:
            continue
        # Use only after checking joint.py, which proves the two-path optimum.
        two = validate(a, b, V, E, proofs[name]['two'])
        three = validate(a, b, V, E, proofs[name]['three'])
        minimum = three+1-two
        pool = [c for c,h in depth(a,b,V,E).items() if h >= minimum]
        cells, cons = problem(a,b,V,E,3,pool)
        if name in ['2092_full', '2173_isolated']:
            cons += alternatives(cells,cons,a,b,S)
        if rebuild:
            path.write_text(pack(generate(len(cells),cons))+'\n')
        upper = bound(len(cells),3,cons,unpack(path.read_text()))
        # A solution better than the witness would have survived the filter.
        print(name, 'minlen cells rows',minimum,len(cells),len(cons),
              'M3 range',three,max(three,min(upper,len(a),len(b))))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:] == ['--rebuild'])
