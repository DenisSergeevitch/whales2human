"""Follow-up to length-plan.md. Positive-length expansion, exact checks."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import lcm

I = (1, 0, 0, 1)


def mat(a, b):
    x, y, z, t = a
    u, v, w, h = b
    return (x*u+y*w, x*v+y*h, z*u+t*w, z*v+t*h)


def minus(a, b):
    return tuple(u-v for u, v in zip(a, b))


def det(a):
    x, y, z, t = a
    return x*t-y*z


@lru_cache(maxsize=None)
def parts(n):
    rows = []

    def step(p, q, d, left, sign):
        if len(left) == n-3:
            rows.append((sign, left + (p, q+d)))
            rows.append((-sign, left + (p+d, q)))
            return
        step(p-1, q-1, d+1, left+(1,), sign)
        step(p-1, q-1, 1, left+(d+1,), -sign)

    step(n-1, n, 1, (), 1)
    assert len(rows) == 2**(n-2)
    assert all(len(v) == n-1 and min(v) > 0 and sum(v) == 2*n for s, v in rows)
    return rows


def laws():
    for i, (p, q, v, t) in enumerate(product(
            (F(1, 3), F(1, 2)), (F(-1, 8), 0, F(1, 8)),
            (0, F(1, 40), F(-1, 40)), (F(-1, 10), F(1, 10)))):
        U = (1, 1-p, 1, -p)
        V = (p, 1-p, 1, -1)
        def original(a):
            return mat(mat(U, a), V)
        R = (F(3, 4), F((-1)**i, 64), F((-1)**(i//2), 64), 1+F((-1)**i, 32))
        Q = (1, 0, 0, q)
        M = (F(1, 2), v, t, F(q, 2))
        D = mat(R, M)
        E = mat(R, minus(Q, M))
        miss = minus(I, R)
        assert all(min(original(a)) >= 0 for a in (miss, D, E))
        P = minus(I, mat(R, minus(I, Q)))
        assert min(original(P)) > 0
        yield R, Q, M, P[3]
    yield (F(3, 4), 0, 0, 1), (1, 0, 0, 0), (F(1, 2), F(1, 20), 0, 0), 0
    q = F(-1, 16)
    M = (F(1, 2), F(1, 16), F(-1, 4), -q/2)
    # Here det(M) is positive. Add a visible singular case explicitly.
    yield (F(3, 4), 0, 0, 1), (1, 0, 0, q), M, q
    v, t = F(1, 40), F(-1, 10)
    yield (F(3, 4), 0, 0, 1), (1, 0, 0, 0), (F(1, 2), v, t, 2*v*t), 0


def main():
    for r in range(2, 8):
        n = 2*r-1
        terms = parts(n)
        tally = 0
        for R, Q, M, lam in laws():
            B = minus(I, Q)
            T = mat(mat(B, R), B)
            assert T[0] == T[1] == T[2] == 0
            assert T[3] == (1-lam)*B[3]
            # Verify also the three added examples at uniform stationarity.
            if R[1:3] == (0, 0):
                H = (1, 1, 1, -1)
                for op in (minus(I, R), mat(R, M), mat(R, minus(Q, M))):
                    assert min(mat(mat(H, op), H)) >= 0
            total = 0
            for A in (M, minus(Q, M), minus(M, minus(Q, M))):
                powers = [I]
                for i in range(max(max(x) for _, x in terms)):
                    powers.append(mat(powers[-1], A))
                # All cuts are rank one, so only coordinate 2 survives.
                # Use integer common denominators for the path products.
                scale = lcm(*(x.denominator for x in A))
                values = [int(g[3]*scale**i) for i, g in enumerate(powers)]
                raw = 0
                for sign, row in terms:
                    z = sign
                    for i in row:
                        z *= values[i]
                    raw += z
                raw = F(raw, scale**(2*n))
                h = A[1]*A[2]
                goal = B[3]**n*h**2*det(A)**(n-1)
                assert goal >= 0
                total += goal
                for j in range(n+1):
                    assert h*raw*T[3]**j*B[3]**(n-j) == goal*(1-lam)**j
                    tally += 1
            assert (total > 0) == bool(M[1]*M[2])
        print("r", r, "checks", n, "span", 4*n+2, "signed terms", len(terms), "comparisons", tally)


if __name__ == "__main__":
    main()
