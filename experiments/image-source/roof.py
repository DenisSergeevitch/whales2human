"""Independent continuous bound from dilation of a feasible H point.

If H works at g+d, the same labels work throughout [H-d,H+d] at g
after intersecting the domain. Each spacing is 1-Lipschitz in H.
When the feasible set at g is one strictly interior segment [a,b],
d cannot exceed (b-a)/2. Equality requires H=(a+b)/2. Test it.
"""
import sys
from fractions import Fraction as F
from decimal import Decimal
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from intervals import feasible, LO, HI, U, raw, sample
from weight_audit import best


def decimal(q):
    return Decimal(q.numerator)/q.denominator


def check(label, data, g):
    (segment,) = feasible(data, g)
    a,b = segment
    assert LO < a <= b < HI
    top, center = g+F(b-a,2*U), F(a+b,2)
    assert feasible(data,top) == [(center,center)]
    assert not feasible(data,top+F(1,2*U))
    cost,H,ones = best(data,top)
    assert H == center
    print(label, 'g*', decimal(top), 'H*', decimal(H/U), 'cost', cost, sorted(ones))
    marks = [(a+b-(i in ones)*H,i,j) for i,seq in data.items() for j,(a,b) in enumerate(seq,1)]
    for (x,i,p),(y,j,q) in combinations(marks,2):
        assert abs(x-y) >= U*top
        if abs(x-y) == U*top:
            print('tight', i,p,j,q)


if __name__ == '__main__':
    (_,first),(_,second)=sample(raw(sys.argv[1]))
    check('first', first, 61)
    check('second', second, 17)
    check('joint', first|second, 17)
