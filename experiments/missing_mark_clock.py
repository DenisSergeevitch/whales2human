"""An unrelated scalar as a control for retrospective fit. See missing-mark-clock-plan.md."""
from bisect import bisect_left, bisect_right
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import permutations, product
from math import comb
from pathlib import Path
import runpy
import sys


def load():
    p = Path(__file__).with_name('missing_mark_caps.py')
    if (not __debug__ or p.is_symlink() or not p.is_file() or p.stat().st_size > 100_000 or
        sha256(p.read_bytes()).hexdigest() !=
        'f2d76b3c554fc6bf942e1e4b2b9b91db115df9f5a2ba238601d1579e069cb995'):
        raise ValueError('Check caps module and enable assertions')
    return runpy.run_path(str(p))


def expectations(spans, width, degrees):
    """Intervals of two rows meet at center separation <= width."""
    s = sorted(spans)
    n = len(s)
    disjoint = Counter(n - bisect_right(s, x+width) + bisect_left(s, x-width) for x in s)
    iid = perm = Fraction()
    for d, count in Counter(degrees).items():
        assert 0 <= d < n
        independent = sum(mult*(k**d) for k, mult in disjoint.items())
        unique = sum(mult*comb(k, d) for k, mult in disjoint.items())
        iid += Fraction(count*independent, n**(d+1))
        perm += Fraction(count*unique, n*comb(n-1, d))
    return iid, perm


def test():
    # A tie, exact boundary contact and one far row. Index zero is the target.
    spans = [0, 0, 40, 100]
    for d in range(4):
        for i, draws in enumerate((product(spans, repeat=4), permutations(spans))):
            ok = [all(abs(a[0]-x)>40 for x in a[1:1+d]) for a in draws]
            assert expectations(spans, 40, [d])[i] == Fraction(sum(ok), len(ok))
    print("Toy draws and permutations passed")


def main(path):
    m = load()
    h = m['h']
    pos, neg = h.read(path)
    neg.sort(key=lambda r: len(r.marks))
    assert len(pos)==1741 and len(neg)==1522 and sum(len(r.marks)==3 for r in neg)==486
    shape = h.conflicts(pos, neg, h.normal, 2*h.RADIUS)
    assert sum(r.bit_count() for r in shape)==44118
    assert h.solve([r & m['FOURS'] for r in shape], 486, (1, 10)).cost == 1536
    fresh = len(pos) + 10*Fraction(486,20) - 1536
    assert fresh == 448
    width = 40*h.UNIT//1000
    timed = h.strip(pos, neg, lambda t: t, width)
    spans = [row.total for row in pos+neg]
    allowed = sum(1 << j for j in m['ALLOW']+(992,))
    assert allowed.bit_count()==76 and (allowed & m['FOURS']).bit_count()==24
    print("Fresh independent centers, expected cap, upper bound", fresh)
    for mask, baseline in ((allowed, 400), (0, 8)):
        assert sum(not r & ~mask for r in shape)==baseline
        print("Permitted rivals", mask.bit_count(), "shape alone", baseline)
        for label, graph in (("shape plus scalar", shape),
                             ("scalar alone", [(1 << len(neg))-1]*len(pos))):
            actual = [r & t for r,t in zip(graph,timed) if not (r & t & ~mask)]
            exposed = h.union(actual)
            assert not exposed & ~mask
            x, y = (exposed & m['FOURS']).bit_count(), (exposed >> 486).bit_count()
            iid, perm = expectations(spans, width, [(r & ~mask).bit_count() for r in graph])
            if mask and graph is shape:
                print("Independent fitted expectation exceeds 448", iid > fresh)
            print(label, "real span, exposed fours and fives", len(actual), x, y)
            print("iid, permutation, real minus iid, iid minus 448",
                  *(f"{float(v):.9f}" for v in (iid,perm,len(actual)-iid,iid-fresh)))


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Enable assertions")
    test()
    if len(sys.argv)>1:
        main(Path(sys.argv[1]))
