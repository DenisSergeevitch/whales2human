"""Exact check of the short mixed-window identities. Standard Python 3.12."""
from collections import Counter
from fractions import Fraction as Z
from itertools import product
from math import comb

# A=[[u,v],[w,z]], Q=diag(1,q), X=[[a,x],[y,d]]. Each variable
# is encoded by a different letter. Multiplication sorts the letters.
OPS = {'A': (('u','v'),('w','z')), 'Q': (('',None),(None,'q')),
       'X': (('a','x'),('y','d'))}

WORDS = (
    (1, 'ABAXAXQXQXA'),     (-1, 'ABAXQXAXQXA'),
    (1, 'ABXQXAAXQXA'),     (-1, 'ABQXQXAXAXA'),
    (-1, 'ABXAAXQXQQXA'),   (1, 'ABXAQXQXQAXA'),
    (-1, 'ABXQXAQXQXAA'),   (1, 'ABXQXQXAAQXA'),
    (-1, 'ABXQXQXAQAXA'),   (1, 'ABQXQXAXQXAA'),
)


def mon(s):
    return ''.join(sorted(s))


def matrix_entry(word, start=0, stop=0):
    """Expand each path of a matrix product as an integer polynomial."""
    previous = [Counter(), Counter()]
    previous[start][''] = 1
    for letter in word:
        updated = [Counter(), Counter()]
        for i,j in product(range(2),repeat=2):
            symbol = OPS[letter][i][j]
            if symbol is None:
                continue
            for key,coef in previous[i].items():
                updated[j][mon(key+symbol)] += coef
        previous = updated
    return previous[stop]


def ten():
    actual = Counter()
    for sign, word in WORDS:
        assert word.startswith('AB') and word.endswith('A')
        assert word.count('B') == 1 and word.count('Q') <= 3
        assert word.count('A') == word.count('X') == 4
        for inside, c in [('', 1), ('Q', -1)]:
            literal = word.replace('B', inside)
            assert 'XX' not in literal
            for key, coef in matrix_entry(literal).items():
                actual[key] += sign*c*coef
    rhs = {mon('vvww'+'q'*i+'ad'*j+'xy'*(2-j)):
           (-1)**(i+j)*comb(3,i)*comb(2,j)
           for i,j in product(range(4),range(3))}
    assert actual == Counter(rhs)
    print('Ten words. Exact nonzero monomials after cancellation', len(rhs))


def length(n,t):
    g = max(n-t,t)
    if g%2:
        return n+2*g+5
    return n+2*g+3+(t==g)


def parts(n,t,j):
    """Coefficient, H exponent, Z exponent, s exponent, direct lambda exponent."""
    if not t:
        yield 1,0,0,0,j
    elif j < t:
        for i in range(j+1):
            yield comb(j,i),t-i,i,j-i,0
    else:
        for i in range(t):
            yield comb(j,i),t-i,i,j-i,0
        for l in range(j-t+1):
            yield comb(j-l-1,t-1),0,t,j-t-l,l


def check(n,t,j):
    # Compare as polynomials in s and delta=lambda-s. H factors out.
    product_coeff = Counter()
    for c,h,i,p,l in parts(n,t,j):
        assert h+i == t and i+p+l == j
        assert l <= n-t and (l==0 or i==t)
        for k in range(l+1):
            product_coeff[p+l-k,i+k] += c*comb(l,k)
        if t>n-t and t%2==0:
            # theta^i phi^d in (H+theta Z)^t (1+phi*(lambda-1))^t
            back = Counter()
            for d in range(l+1):
                scale = Z(comb(l,d),comb(t,i)*comb(t,d))
                for k in range(d+1):
                    back[k] += scale*comb(t,i)*comb(t,d)*comb(d,k)*(-1)**(d-k)
                # The theta*phi slot uses an R and no C.
                caps = (d,2*t-i)
                assert caps[0] <= n-t and (not d or caps[1] <= t)
                marks = 8+4*(t//2-1)+i+d+p
                assert marks <= length(n,t)
            assert back == Counter({l: 1})
        else:
            g = max(t,n-t)
            slots = g-(g%2==0)
            # Hs can absorb one scalar s per remaining H.
            second = l+max(0,p-h)
            extra = max(0,second-slots)
            assert 0 <= extra <= 1 and slots%2 == 1
            assert t <= slots and second-extra <= slots
            assert 7+2*(slots-1)+i+l+p <= length(n,t)
    assert product_coeff == Counter({(j-k,k):comb(j,k) for k in range(j+1)})


def minima(n,price):
    costs = [max(2*t,price*(n-t)+t) for t in range(n+1)]
    designs = [t for t,c in enumerate(costs) if c==min(costs)]
    # At minimum price, each design exhausts at least one of its offers.
    for t in designs:
        assert min(costs)<max(2*t+1,price*(n-t)+t+1)
    return min(costs),min(length(n,t) for t in designs)


def main():
    ten()
    count = 0
    print('n, lengths in increasing t, price-2 minimum cost and length')
    for n in range(3,22,2):
        for t,j in product(range(n+1),repeat=2):
            check(n,t,j)
            count += 1
        cost, shortest = minima(n,2)
        assert cost == (4*n+2)//3
        assert shortest == length(n,2*n//3)
        print(n,[length(n,t) for t in range(n+1)],cost,shortest)
    print('Exact allocation and coefficient tests',count)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O.')
    main()
