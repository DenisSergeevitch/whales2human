"""One hidden role, selection, and a delayed response to a common input."""
from fractions import Fraction as R
from itertools import product
from math import prod

roles = range(3)
edges = ((0, 1), (1, 2), (2, 0))
H = [[R(x, 30) for x in row] for row in ((4, 4, 2), (2, 4, 4), (4, 2, 4))]


def matrix(n, f):
    return [[f(i, j) for j in range(n)] for i in range(n)]


def visible(f):
    return matrix(3, f)


def total(A):
    return sum(map(sum, A))


def odds(A):
    return prod(A[i][j]/A[j][i] for i, j in edges)


def normalized(A):
    return visible(lambda i, j: A[i][j]/total(A))


def printrow(name, row):
    print(name, ' '.join(map(str, row)))


def stationary(P):
    """Solve balance with a final normalization equation."""
    n = len(P)
    assert all(min(row) >= 0 and sum(row) == 1 for row in P)
    A = [[P[i][j]-(i == j) for i in range(n)]+[R(0)] for j in range(n-1)]
    A.append([R(1)]*(n+1))
    for j in range(n):
        k = next(i for i in range(j, n) if A[i][j])
        A[k], A[j] = A[j], A[k]
        A[j] = [x/A[j][j] for x in A[j]]
        for i in range(n):
            if i != j:
                A[i] = [x-A[i][j]*y for x, y in zip(A[i], A[j])]
    pi = [row[-1] for row in A]
    assert all(sum(pi[i]*P[i][j] for i in range(n)) == pi[j] > 0 for j in range(n))
    return pi


def observe(P, s, t):
    """Direct and indirect selector probabilities s,t for a stationary chain."""
    pi = stationary(P)
    q = visible(lambda i, j: pi[i]*P[i][j])
    b = visible(lambda i, j: pi[i]*P[i][3]*P[3][j]/(1-P[3][3]) if len(P) == 4 else R(0))
    assert total(q)+total(b) == sum(pi[:3])
    trace = visible(lambda i, j: (q[i][j]+b[i][j])/pi[i])
    assert stationary(trace) == [x/sum(pi[:3]) for x in pi[:3]]
    for A in s, t:
        assert all(0 <= x <= 1 for row in A for x in row)
    selected = visible(lambda i, j: s[i][j]*q[i][j]+t[i][j]*b[i][j])
    assert normalized(selected) == H
    rate = total(visible(lambda i, j: t[i][j]*b[i][j]))/total(selected)
    printrow('bridge, hidden share, odds of selection/direct/trace',
             (rate, 1-sum(pi[:3]), odds(s), odds(q), odds(trace)))
    return rate, odds(q), trace


def construct(delta):
    """Change one transition into an excursion without changing the trace."""
    V = visible(lambda i, j: R(2 if (i, j) == (0, 1) else 1))
    raw = visible(lambda i, j: H[i][j]/V[i][j])
    Q = visible(lambda i, j: raw[i][j]/sum(raw[i]))
    nu = stationary(Q)
    unscaled = visible(lambda i, j: V[i][j]*sum(raw[i])/nu[i])
    s = visible(lambda i, j: unscaled[i][j]/max(map(max, unscaled)))
    P = [row[:] for row in Q]
    if delta:
        P = [row+[R(0)] for row in P]+[[R(0), R(1), R(0), R(0)]]
        P[0][3] = Q[0][1]*delta/H[0][1]
        P[0][1] -= P[0][3]
    rate, direct, trace = observe(P, s, s)
    assert trace == Q and rate == delta
    assert direct == (1-delta/min(H[i][j] for i, j in edges))*odds(H)/2


def reversible():
    # Three equiprobable independent roles, directional selection.
    s = visible(lambda i, j: 6*H[i][j])
    assert observe(visible(lambda i, j: R(1, 3)), s, s)[:2] == (0, 1)
    assert odds(s) == 8
    # Four independent roles. Direct masses 1/16, excursion masses 1/48.
    B = visible(lambda i, j: R(1, 10) if (i, j) == (0, 1) else R(0))
    s = visible(lambda i, j: 16*(H[i][j]-B[i][j])/5)
    t = visible(lambda i, j: 48*B[i][j]/5)
    assert observe(matrix(4, lambda i, j: R(1, 4)), s, t)[:2] == (R(1, 10), 1)
    assert odds(s) == 2


def delayed_input():
    # Enumerate hidden binary inputs of length three and four, respectively.
    def prob(word):
        mass = R(0)
        for z in product((0, 1), repeat=len(word)+1):
            means = [2 if i else j for i, j in zip(z, z[1:])]
            mass += prod(R(8 if x == y else 1, 10) for x, y in zip(word, means))
        return mass / 2**(len(word)+1)

    joint = visible(lambda i, j: prob((i, j)))
    Markov = visible(lambda i, j: joint[i][j]/sum(joint[i]))
    pi = stationary(Markov)
    assert joint == visible(lambda i, j: pi[i]*Markov[i][j])
    diff = {}
    for i, j, k in product(roles, repeat=3):
        diff[i, j, k] = prob((i, j, k))-joint[i][j]*Markov[j][k]
    print('common input pair odds', odds(joint))
    for row in joint:
        printrow('pair', row)
    print('triple differences', sum(x != 0 for x in diff.values()), 'of 27')
    print('111 observed and Markov', prob((0, 0, 0)), joint[0][0]*Markov[0][0])
    assert any(diff.values())


if __name__ == '__main__':
    print('selected odds', odds(H))
    for epsilon in (R(0), R(1, 10), R(7, 60)):
        construct(epsilon)
    reversible()
    delayed_input()
