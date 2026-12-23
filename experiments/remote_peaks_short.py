"""T-986 post hoc. Retain the T-983 deletion labels and T-986 peak rules."""
from collections import Counter
from fractions import Fraction
from itertools import pairwise, product
from math import log
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from remote_peaks import MS, clips, select, train


def flags(g):
    a,b,c = g
    p,q = sorted((a,c))
    def contrast(i,j):
        return Fraction(max(i,j),min(i,j))
    merged = max(contrast(a+b,c),contrast(a,b+c))
    assert merged==Fraction(q+b,p)
    targets = sorted((contrast(a,b),contrast(b,c)))
    scores = tuple(merged<t for t in targets)
    assert scores==(b*(q+b)<p*p,b*(q+b)<p*q)
    # Independently compare the unmerged and merged log imbalances.
    rival = max(abs(log((a+b)/c)),abs(log(a/(b+c))))
    for t,u,answer in zip(targets, sorted((abs(log(a/b)),abs(log(b/c)))), scores):
        assert abs(rival-u)>1e-12 or merged==t
        assert (rival<u-1e-12)==answer
    return scores


def gaps(t):
    return [y-x for x,y in pairwise(t)]


def check_range(t):
    a,b,c = gaps(t)
    assert min(a,b,c)>3*MS
    small,large = sorted((a,c))
    # Permit independent ±3 ms errors for each gap. A positive
    # lower bound for Both also proves the weaker Tolerance flag.
    margin = (small-3*MS)**2-(b+3*MS)*(large+b+6*MS)
    corners = [flags(gaps([x+d for x,d in zip(t,u)])) for u in
               product((-144,144),repeat=4)]
    print('lower margin (ms squared), corner counts',Fraction(margin,MS**2),
          Counter(corners))
    if margin>0:
        assert all(all(v) for v in corners)


def replay(root,loader=clips):
    rows,pins = select(root)
    counts = Counter()
    for name in sorted(set(r[1] for r in rows)):
        group = [r for r in rows if r[1]==name]
        windows = dict(loader(root,name,pins[name+'.WAV'],group))
        for day,_,i,t in group:
            trains = [t]+[train(windows,i,t,e,0) for e in (0,1)]
            assert all(trains)
            for j in (0,3):
                gs = [gaps(v)[j:j+3] for v in trains]
                results = [flags(g) for g in gs]
                counts[j,tuple(results)] += 1
                if len(set(results))>1 or any(results[0]):
                    print('day, row, half, flags, shortest in samples',day,
                          name,i,j,results,[min(v) for v in gs])
                if j==3 and all(results[0]):
                    check_range(t[3:])
    for k,count in sorted(counts.items()):
        print('counts',k,count)


if __name__=='__main__':
    replay(Path(sys.argv[1]))
