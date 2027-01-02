"""Verify the expansion on physical channels, including a direct 8-mark replay."""
from functools import lru_cache
from fractions import Fraction as R
from itertools import product
from pathlib import Path
import runpy

score = runpy.run_path(str(Path(__file__).with_name("score.py")))
I = (1, 0, 0, 1)
O = (0, 0, 0, 0)


def scale(a, v):
    return tuple(a*x for x in v)


def add(v, w):
    return tuple(x+y for x, y in zip(v, w))


def sub(v, w):
    return add(v, scale(-1, w))


def mul(x, y):
    a, b, c, d = x
    e, f, g, h = y
    return (a*e+b*g, a*f+b*h, c*e+d*g, c*f+d*h)


def det(x):
    a, b, c, d = x
    return a*d-b*c


def inv(x):
    a, b, c, d = x
    return scale(R(1)/det(x), (d, -b, -c, a))


def check(p, miss, yes, exhaustive=False):
    p, miss, yes = [scale(R(1, 20), x) for x in (p, miss, yes)]
    zero = sub(sub(p, miss), yes)
    assert min(*zero, *yes, *miss) >= 0
    assert p[0]+p[1] == p[2]+p[3] == 1
    r = sub(I, miss)
    m = mul(inv(r), yes)
    q = mul(inv(r), add(yes, zero))
    a = q[2]/(q[1]+q[2])
    lam = p[0]+p[3]-1
    beta = q[1]+q[2]

    def expect(z):
        return a*(z[0]+z[1])+(1-a)*(z[2]+z[3])

    h = expect(mul(m, m))-expect(m)**2
    print("lambda", lam, "h", h)
    for k in (1, 2, 3):
        power = k - k % 2
        W = R(0)
        out = {}
        for op in (m, sub(q, m), sub(scale(2, m), q)):
            h_op = expect(mul(op, op))-expect(op)**2
            W += beta**3*h_op**2*det(op)**power
            ops = {"A": op, "Q": q, "R": r}

            @lru_cache(None)
            def value(word):
                return mul(value(word[:-1]), ops[word[-1]]) if word else I

            for kind in ("W", "U", "I"):
                for j in range(1 if kind == "I" else k+1):
                    accum = out.get((kind, j), O)
                    for sign, word in score["terms"](k, j, kind):
                        assert "RR" not in word and word.count("R") == j
                        assert word[0] != "R" and word[-1] != "R"
                        limit = score["length"](k)+(kind == "U")
                        assert len(word)-j <= limit
                        accum = add(accum, scale(sign, value(word)))
                    out[kind, j] = accum

        assert (W > 0) == (h != 0)
        assert out["I", 0] == scale(beta*W, I)
        for j in range(k+1):
            assert expect(out["W", j]) == W*(1-lam)**j
            assert expect(out["U", j]) == beta*W*(1-lam)**j

        if k == 1 and exhaustive:
            fn = score["compile_score"](k, R(1, 2))
            free = (sub(q, m), m)
            checked = (zero, yes)
            mass = total = R(0)
            for bits in product(range(2), repeat=8):
                for i, answer in product(range(7), range(2)):
                    z = I
                    for j, v in enumerate(bits):
                        mat = free[v]
                        if j == i+1:
                            mat = checked[v] if answer else mul(miss, mat)
                        z = mul(z, mat)
                    prob = expect(z)/7
                    mass += prob
                    total += prob*fn(bits, {i: answer})
            assert mass == 1 and total == -2*lam*W
            print("3584 cells, mean", total)
    print("W and U moments for budgets 1, 2, 3 and scalar matrix verified")


if __name__ == "__main__":
    check((14, 6, 9, 11), (4, 1, 3, 2), (2, 4, 5, 1), True)
    check((6, 14, 12, 8), (1, 4, 3, 2), (3, 3, 6, 1), True)
    check((8, 12, 10, 10), (2, 4, 2, 2), (3, 4, 4, 4))
    # Added after replay: the first positive-lambda control had h = 0.
    check((14, 6, 9, 11), (4, 1, 3, 2), (6, 3, 2, 1), True)
    check((8, 12, 12, 8), (8, 0, 0, 8), (0, 12, 0, 0))
