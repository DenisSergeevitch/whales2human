"""T-4421. One registered process and two opposite true signs."""
from fractions import Fraction as F
from itertools import product
from math import ceil, comb


def chain(p):
    return [[1-p, p], [p, 1-p]]


def mult(a, b):
    return [[sum(x*y for x, y in zip(row, col)) for col in zip(*b)] for row in a]


def add(a, b):
    return [[x+y for x, y in zip(u, v)] for u, v in zip(a, b)]


def scale(q, a):
    return [[q*x for x in row] for row in a]


def inverse(a):
    (x, y), (v, w) = a
    return scale(1/(x*w-y*v), [[w, -y], [-v, x]])


def excess(P, n):
    total = F(0)
    for word in product((0, 1), repeat=n):
        p = F(1, 2)
        changes = 0
        for a, b in zip(word, word[1:]):
            p *= P[a][b]
            changes += a != b
        k = sum(word)
        total += p*(changes-F(2*k*(n-k), n))
    return total


def example(miss):
    eye = chain(F(0))
    recorded = chain(F(3, 5))
    # Artificial analogue of diagonal omissions. D is the sum of
    # exact-label registration matrices. Their columns give the marks.
    F0 = scale(miss, eye)
    D = scale(1-miss, recorded)
    P = add(F0, D)
    Q = mult(inverse(add(eye, scale(-1, F0))), D)
    assert Q == recorded
    H = scale(F(1, 2), Q)
    J = mult(H, Q)
    G = scale(F(1, 2), D)
    # First two marks, first gap empty and first/third table respectively.
    R = mult(G, inverse(H))
    Qstar = mult(J, inverse(H))
    Pstar = add(eye, mult(R, add(Qstar, scale(-1, eye))))
    assert Pstar == P
    lam = P[0][0]+P[1][1]-1
    assert (1-miss)*F(3, 5) == P[0][1]
    yes_true = F(3, 4)/(1-miss)
    assert F(4, 5) <= yes_true <= 1
    assert scale(yes_true, G) == scale(F(3, 4), H)
    for n in range(3, 11):
        val = sum((n-j)*(lam**j-lam) for j in range(2, n))/n
        assert excess(P, n) == val and val*lam < 0
    print("miss, adjacency, yes on adjacency, true switch, eigenvalue, excess at 8",
          miss, 1-miss, yes_true, P[0][1], lam, excess(P, 8))
    return H, J


def power():
    # Worst variance and mean answers from worst.py, rounded upwards.
    for q, v, cost in ((F(9, 8), F(1015980, 10**6), F(2317102, 10**6)),
                       (F(6, 5), F(2523966, 10**6), F(2117761, 10**6))):
        n = ceil(19*144*(v+F(3, 16)))
        assert (v+F(3, 16))/(v+F(3, 16)+F(n, 144)) <= F(1, 20)
        print("gate, independent windows, mean total answers at most", q, n, ceil(n*cost))
    best = None
    for k in range(1, 31, 2):
        error = sum(F(comb(k, j)*4**(k-j), 5**k) for j in range(k//2+1, k+1))
        margin = (1-7*error)/12
        if margin <= 0:
            print("fixed", k, "no separated interval")
            continue
        # exp(-3) < 1/20. Use 3 as a simple sufficient threshold.
        n = ceil(3/(2*margin*margin))
        assert 2*n*margin**2 >= 3
        print("fixed votes, windows, total", k, n, k*n)
        option = k*n, k, n
        if best is None or option < best:
            best = option
    print("best sufficient fixed budget in this grid, votes, windows", *best)


if __name__ == "__main__":
    assert example(F(1, 4)) == example(F(1, 12))
    # Central binomial bound in the independent-depth converse.
    for k in range(1, 1001):
        assert 4*k*comb(2*k, k)**2 >= 16**k
    print("central binomial inequality checked through length", 2*k)
    power()
