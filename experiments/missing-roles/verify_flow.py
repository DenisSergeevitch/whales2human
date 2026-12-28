"""Independent forward checks of the missing-roles algebra. Python 3.11+, no files."""
from fractions import Fraction as F
from itertools import product


def solve(a, b, start, p):
    """Absorption in label 1 and expected true wait from a retained start.

    The next latent step comes first. A rejection continues the same
    problem from the candidate state, with the last retained start fixed.
    Eliminate from two equations, carrying two right-hand sides together.
    """
    rows = []
    for i, row in enumerate(((1-a, a), (b, 1-b))):
        rows.append([F(i == j) - row[j]*(1-p[j]) for j in (0, 1)]
                    + [row[1]*p[1], F(1)])
    for i in (0, 1):
        pivot = rows[i][i]
        rows[i] = [v/pivot for v in rows[i]]
        rows[1-i] = [x - rows[1-i][i]*y for x, y in zip(rows[1-i], rows[i])]
    return rows[start][2:]


def forward(a, b, gates):
    (A, m), (stay, n) = (solve(a, b, i, gates[i]) for i in (0, 1))
    B = 1-stay
    return ((1-A, A), (B, stay)), (A+B)/(B*m+A*n)


def gate(x, y, u, extra):
    """For a desired switch u and extra delay, return accept-same, accept-opposite."""
    z = max((u-x)/x, (x-u)/y) + extra
    d, e = (u-x+y*z)/(x+y), (x-u+x*z)/(x+y)
    assert min(d, e) >= 0
    return ((1-u)/(1-u+d) if u != 1 else F(d == 0), u/(u+e))


def budgets():
    pairs = [(F(1), F(1)), (F(1, 2), F(1, 2)), (F(2, 11), F(2, 11)),
             (F(1), F(1, 3)), (F(1, 17), F(1)), (F(1, 3), F(2, 5))]
    for (a, b), (A, B), extra in product(pairs, pairs, [F(0), F(3, 7)]):
        gates = (gate(a, b, A, extra), gate(b, a, B, extra)[::-1])
        Q, retention = forward(a, b, gates)
        assert Q[0][1] == A and Q[1][0] == B
        t0 = max(A/a, (a+b-A)/b)
        t1 = max(B/b, (a+b-B)/a)
        assert retention == (A+B)/(B*t0+A*t1+(A+B)*extra)
        if a == A and b == B and not extra:
            assert retention == 1
    print("72 exact absorption checks, including endpoint and no-deletion cases")


def noise():
    for a, b in [(F(1), F(1)), (F(1, 3), F(2, 3)), (F(1, 4), F(3, 7))]:
        p = F(2, 7), F(3, 5)
        Q, retention = forward(a, b, (p, p))
        assert retention == (b*p[0]+a*p[1])/(a+b)
        lam = 1-Q[0][1]-Q[1][0]
        assert lam == (1-a-b)/(1-a-b+a/p[0]+b/p[1])
        mu = Q[1][0]/(Q[0][1]+Q[1][0])
        for e0, e1 in [(F(1), F(1)), (F(0), F(1)), (F(1, 3), F(2, 3)),
                       (F(1, 4), F(1, 6))]:
            r = e0, 1-e1
            mean = mu*r[0]+(1-mu)*r[1]
            weight = mu*r[0], (1-mu)*r[1]
            for k in range(1, 5):
                weight = tuple(sum(weight[i]*Q[i][j] for i in (0, 1)) for j in (0, 1))
                cov = sum(weight[i]*r[i] for i in (0, 1)) - mean**2
                assert cov == mu*(1-mu)*(1-e0-e1)**2*lam**k
    print("48 exact noise and lag checks")


def examples():
    for a, same, switch in [(F(2, 11), F(4, 7), F(4, 7)),
                            (F(1, 2), F(6, 7), F(2, 7)),
                            (F(1), F(1), F(1, 4))]:
        Q, retention = forward(a, a, ((same, switch), (switch, same)))
        assert retention == F(4, 7)
        for length in range(1, 9):
            for word in product((0, 1), repeat=length):
                law, repeated = F(1, 2), 0
                for i, j in zip(word, word[1:]):
                    law *= Q[i][j]
                    repeated += i == j
                assert law == F(3**repeated, 2*4**(length-1))
        print(f"latent switch {a}: 510 words matched, R={retention}, "
              f"P(wait=1)={(1-a)*same+a*switch}")


if __name__ == "__main__":
    budgets()
    noise()
    examples()
