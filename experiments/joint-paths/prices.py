"""Second integer proof using residuals covered by chains of incompatible cells."""
from bisect import bisect_left, insort
from itertools import product
from pathlib import Path
import json
import runpy
import sys


def chains(a, b, rate, err, residual):
    """Cover the positive integer weights by chains of incompatible cells."""
    margin = 8000*err
    cells = []
    for (i,j), weight in residual.items():
        if weight > 0:
            y = 2000*(b[j]-a[i])
            t = rate*(a[i]+b[j])
            cells.append((y-t, y+t, weight))
    cells.sort()
    available = []
    cursor = total = 0
    for u, w, need in cells:
        # Start with one chain per copy. An earlier endpoint can be
        # joined once, if both coordinates increase by more than margin.
        while cells[cursor][0]+margin < u:
            _, z, copies = cells[cursor]
            insort(available, (z,copies))
            cursor += 1
        while need:
            pos = bisect_left(available, (w-margin,))
            if not pos:
                break
            z, copies = available.pop(pos-1)
            used = min(copies, need)
            if copies > used:
                insort(available, (z,copies-used))
            need -= used
        total += need
    return total


def bound(a, b, rate, err, pool, fixed, prices):
    scale, left, right, corrections = prices
    assert type(scale) == int and scale > 0
    assert len(left) == len(a) and len(right) == len(b)
    assert all(type(w) == int and w >= 0 for w in left+right)
    base = sum(left)+sum(right)
    weight = {(i,j): scale-left[i]-right[j] for i,j in pool}
    for i,j,q in corrections:
        assert (i,j) in weight and type(q) == int
        weight[i,j] += q
        # The cell contributes -q to the base if used, zero otherwise.
        base -= q*fixed.get((i,j), int(q<0))
    width = chains(a,b,rate,err,weight)
    return scale, base, width, (base+2*width)//scale


def check(directory, here):
    joint = runpy.run_path(str(here/'joint.py'))
    witnesses = json.loads((here/'joint.json').read_text())
    prices = json.loads(Path(__file__).with_name('prices.json').read_text())
    rate, err = joint['V'], joint['E']
    for name,a,b,one in joint['samples'](directory):
        groups = witnesses[name]['two']
        assert len(groups) == 2
        lower = joint['validate'](a,b,rate,err,groups)
        depth = joint['depth'](a,b,rate,err)
        pool = [z for z,h in depth.items() if h > lower-one]
        split = [(187,186), (135,135)] if name == '2173_full' else []
        assert len(prices[name]) == 2**len(split)
        for bits, row in zip(product((0,1),repeat=len(split)),prices[name]):
            d,c,w,upper = bound(a,b,rate,err,pool,dict(zip(split,bits)),row)
            assert upper <= lower
            print(name,bits,'cells scale base chains bound',len(pool),d,c,w,upper)


if __name__ == '__main__':
    here = Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).parent
    check(sys.argv[1],here)
