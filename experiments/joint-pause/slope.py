"""Verify the sign for every positive common odds increase, using rational arithmetic."""
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import score


def bound(rows):
    def terms(v):
        growing, falling = F(0), F(0)
        for weight, y, p in rows:
            h = p*(1-p)/(1-v*(1-p))
            if y:
                growing += weight*2*(1-p)*h
            else:
                falling -= weight*2*p*h
            falling -= weight*v*h*h
        return growing, falling

    def split(a, b, low, high, depth):
        upper = high[0] + low[1]
        if upper < 0:
            return 1, upper
        middle = (a+b)/2
        value = terms(middle)
        if sum(value) > 0:
            raise ArithmeticError(f'Witness f={1/(1-middle)}')
        if depth >= 24:
            raise ArithmeticError('Unresolved interval')
        i, x = split(a, middle, low, value, depth+1)
        j, y = split(middle, b, value, high, depth+1)
        return i+j, max(x,y)

    return split(F(0), F(1), terms(F(0)), terms(F(1)), 0)


def main(args):
    sample = score.sample(score.build(args))[0]
    y, group, flag, prob = score.predict(sample)
    sizes = Counter(map(int,group))
    rows = [(F(1, len(sizes)*sizes[int(k)]), int(a), F(float(p)))
            for a,k,take,p in zip(y,group,flag,prob) if take]
    pieces, upper = bound(rows)
    assert upper < 0
    print('affected rows', len(rows), 'dyadic intervals', pieces)
    print('upper on gain divided by 1 - 1/f, rounded up in billionths',
          -((-upper*10**9)//1))


if __name__ == '__main__':
    main(score.parse())
