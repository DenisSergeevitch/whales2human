"""T-4547. Known rate of common failures, unknown split across roles."""
from dataclasses import replace
from fractions import Fraction as F
from itertools import combinations, product
from math import prod
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from model import (I, ID, PAIRS, benchmark, add, minus, data, matrix, scale,
                   stationary, table)
from recover import recover
from witness import compare


def setup():
    u = F(1,10)
    q = (F(1,2)-u*u/4)/(1-u)
    base = benchmark()
    p = ((1-q,q),(q,1-q))
    split = data([8,2,7,3],10)
    total = minus(p,base.f)
    d0 = matrix(lambda i,j: total[i][j]*split[i][j])
    return u, replace(base,d=(d0,minus(total,d0)))


def expand(base, u, fraction):
    pi = stationary(base.p)
    s = u*fraction,u*(1-fraction)
    shares = tuple((1-u)*pi[i]+s[i] for i in I)
    r = tuple(s[i]/shares[i] for i in I)
    row = tuple(1-x for x in r)
    blind = scale(r,ID)
    alt = replace(base,f=add(blind,scale(row,base.f)),
                  d=tuple(scale(row,m) for m in base.d),blind=blind)
    alt.check()
    assert shares == stationary(alt.p)
    assert sum(shares[i]*alt.blind[i][i] for i in I)==u
    assert alt.rate == (1-u)*base.rate
    assert alt.lam == 1-alt.rate/(2*shares[0]*shares[1])
    return alt


def enumerate_paths(model,n):
    p = model.p
    pi = stationary(p)
    mass = changes = reference = F(0)
    for word in product(I,repeat=n):
        edges = list(zip(word,word[1:]))
        weight = pi[word[0]] * prod(p[i][j] for i,j in edges)
        mass += weight
        changes += weight*sum(i!=j for i,j in edges)
        reference += weight*F(2*word.count(0)*word.count(1),n)
    expected = 2*pi[0]*pi[1]*sum(F(2*(n-j),n)*(1-model.lam**j)
                                 for j in range(1,n))
    assert mass==1 and changes==(n-1)*model.rate and reference==expected
    assert model.lam*(changes-reference)<0
    return changes-reference


def main():
    u,base = setup()
    print("invisible share, effective change",u,base.rate)
    first,second = [expand(base,u,x) for x in (F(1,2),F(1,20))]
    compare(first,second,PAIRS)
    for model in (first,second):
        pi = stationary(model.p)
        missing = sum(pi[i]*sum(model.f[i]) for i in I)
        print("true shares",*pi,"all misses",missing)
        print("invisible transition probabilities",*(model.blind[i][i] for i in I))
        print("excess on n=3..8", *(f"{float(enumerate_paths(model,n)):+.9f}" for n in range(3,9)))
        for menu in combinations(PAIRS,2):
            fit = recover(table(model,menu))
            assert fit == base or fit == base.swapped()
    values = [expand(base,u,F(i,100)).lam for i in range(101)]
    print("determinant range",min(values),max(values))
    assert max(values)==values[50] and min(values)==values[0]==values[-1]
    print("all six effective fits and both path enumerations agree")


if __name__ == "__main__":
    main()
