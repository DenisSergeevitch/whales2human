"""Exact fixed-count countercheck for one common hidden condition."""
from fractions import Fraction as F
from math import comb, log
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import counts, fixed, masses, tails


def blocks(n, d, visible):
    def law(p):
        return [comb(n, j) * p**j * (100-p)**(n-j) for j in range(n+1)]
    neg = list(zip(law(50-d), law(55-d)))
    pos = list(zip(law(50+d), law(55+d)))
    if visible:
        return neg + pos
    return [(a+b, c+e) for (a,c), (b,e) in zip(neg,pos)]


def best(m, n, d, visible):
    # Find a candidate tie cheaply, then verify the exact likelihood ordering.
    denom = 20**m * 2 * 100**n
    entries = blocks(n, d, visible)
    pqs = masses(m)
    ranking = []
    for j, (u,v) in enumerate(entries):
        intercept = log(v)-log(u)+m*log(.9)
        ranking.extend((intercept + i*log(11/9), i, j) for i in range(m+1))
    remaining = denom//20
    for _, i, j in sorted(ranking, reverse=True):
        p = pqs[i][0] * entries[j][0]
        if remaining <= p:
            num, den = pqs[i][1]*entries[j][1], p
            break
        remaining -= p

    a = b = aeq = beq = 0
    for u, v in entries:
        # For this second count (and sign if revealed), the ratio
        # strictly increases with the number in the 405 block.
        left, right = 0, m+1
        while left < right:
            k = (left+right)//2
            p, q = pqs[k]
            if q*v*den > p*u*num:
                right = k
            else:
                left = k+1
        p, q = tails(m)[left]
        a += p*u
        b += q*v
        if left:
            p, q = pqs[left-1]
            if q*v*den == p*u*num:
                aeq += p*u
                beq += q*v
    budget = denom//20 - a
    assert 0 <= budget <= aeq and aeq > 0
    power = (b + F(budget,aeq)*beq)/denom
    # For any test of size <=5%, power <= lambda/20 + sum(Q-lambda P)+.
    upper = F(num,20*den) + F(b*den-a*num,denom*den)
    assert power == upper
    return power


if __name__ == "__main__":
    m, n = counts()
    for d in (0, 1, 2, 3, 5):
        hidden, visible = [best(m,n,d,shown) for shown in [False, True]]
        assert hidden <= visible
        if d == 0:
            assert hidden == visible == fixed(m+n)
        print("±%d pp, maximum power hidden %.9f visible %.9f" % (d,hidden,visible))
