"""Replay the binary checks in plan.md, using exact population probabilities."""
import sys
from collections import Counter
from itertools import product as tuples
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from laws import F, Law, inverse, product, total

MARKS = ("0-", "1-", "-0", "-1", "00", "01", "10", "11")
BIT = tuple(int(m.replace("-", "")[0]) for m in MARKS)


def grid_law(a, b, rates):
    p = [[1-a, a], [b, 1-b]]
    f = [[p[i][j] * (1-rates[2*i+j]) for j in range(2)] for i in range(2)]

    def cell(i, j, mark):
        left, right, both = 1+2*j+i, 2+i, 3+2*i+j
        mass = (p[i][j] - f[i][j]) / (left + right + both)
        if "-" in mark:
            weight = left if mark[1] == "-" else right
            return mass * weight * (3 if str(j) in mark else 1) / 4
        return mass * both * (2, 3, 9)[mark.count(str(j))] / 17

    return Law(f, [[[cell(i, j, m) for j in range(2)] for i in range(2)]
                   for m in MARKS])


def example(k, z, mix=False):
    """At each step choose a joint target before two independent errors."""
    def matrix(t):
        return [[F(1, 4) + (t if i == j else -t)/2 for j in range(2)]
                for i in range(2)]

    def report(mark, target):
        prob = F(1, 4) if "-" in mark else F(1, 2)
        for digit in mark.replace("-", ""):
            prob *= F(3, 4) if int(digit) == target else F(1, 4)
        return prob

    def rate(i, j, m):
        now = report(m, j)
        return (3*now + report(m, i))/4 if mix else now

    d = matrix(k*z)
    return Law(matrix(1-z), [[[d[i][j] * rate(i, j, m) for j in range(2)]
                              for i in range(2)] for m in MARKS])


def collapse(law):
    return Law(law.f, [total(m for m, label in zip(law.d, BIT) if label == b)
                       for b in (0, 1)])


def moments(law):
    """Form the raw lag-one, lag-two and adjacent tables, then center."""
    left = [product(law.w, m)[0] for m in law.m]
    mu = [sum(v) for v in left]
    first = [product(m, law.one) for m in law.m]
    second = [product(law.q, v) for v in first]
    adj = [product(m, law.one) for m in law.d]
    # A changes BOTH margins. Subtract the unconditional retained means.
    detection = total(law.d)
    ax = [sum(product([v], detection)[0]) for v in left]
    ay = [product(law.w, v)[0][0] for v in adj]
    mass = sum(ax)
    assert mass == sum(ay)
    for i, row in enumerate(left):
        x = mu[i]
        for j, y in enumerate(mu):
            def pair(columns):
                return row[0]*columns[j][0][0] + row[1]*columns[j][1][0]

            g = pair(first) - x*y
            c = pair(second) - x*y
            d = pair(adj) - y*ax[i] - x*ay[j] + x*y*mass
            yield i, j, g, c, d


def eigen(p):
    return 1 - p[0][1] - p[1][0]


def estimate(g, c, d):
    return 1 + (c-g)*d/(g*g)


def sign(x):
    return "+" if x > 0 else "-" if x < 0 else "0"


def grid(strict):
    rates = [F(i, 4) for i in (1, 2, 3)]
    steps = [F(1)] if strict else [F(i, 8) for i in range(1, 8)]
    signs, counts = Counter(), Counter()
    for a, b in tuples(steps, repeat=2):
        for r in tuples(rates, repeat=4):
            law = grid_law(a, b, r)
            truth = eigen(law.p)
            signs[sign(truth) + sign(eigen(law.q))] += 1
            cells = list(moments(law))
            ref = next((v for v in cells if v[2]), None)
            if ref:
                i0, j0, g0, c0, d0 = ref
                G = {(i, j): g for i, j, g, c, d in cells}
            for i, j, g, c, d in cells:
                if ref:
                    assert g*g0 == G[i, j0]*G[i0, j]
                    assert c*g0 == c0*g and d*g0 == d0*g
                else:
                    assert not (c or d)
                if g:
                    assert estimate(g, c, d) == truth
                    counts["scored"] += 1
                    counts["with c=0"] += not c
                else:
                    counts["abstained"] += 1
    print("strict" if strict else "grid", sum(signs.values()),
          "models, signs (true, retained)", dict(sorted(signs.items())))
    print(dict(counts), "mismatches and failed restrictions 0")


def test_bit(law):
    i, j, g, c, d = list(moments(collapse(law)))[-1]
    truth = eigen(law.p)
    print("lambda", truth, "g c d", g, c, d, end=" ")
    if not g:
        print("abstain")
        return
    assert estimate(g, c, d) == truth
    bits = collapse(law)
    one = bits.m[1]
    mu = product(bits.w, one, bits.one)[0][0]
    cell = product(bits.w, one, one, bits.one)[0][0]
    hit = product(bits.w, one, bits.d[1], bits.one)[0][0]
    # Flip with probability .01 everywhere, then only in the 11 cell.
    for change, chance in [(g-2*d, F(1)), ((1-mu)**2 * (cell-2*hit), cell)]:
        guess = estimate(g, c, d + change/100)
        bound = chance/100 * max(mu, 1-mu)**2 * abs(c-g)/g**2
        assert abs(guess-truth) <= bound
        print("estimate", guess, "bound", bound, end=" ")
    print()


def compare():
    for k in (F(-1, 4), F(0)):
        for mix in ([False] if k else [False, True]):
            print("k", k, "mixed target", mix)
            a, b = [example(k, z, mix) for z in (F(3, 5), F(11, 10))]
            if not mix:
                assert a.m == b.m and a.w == b.w
                assert eigen(a.p)*eigen(b.p) < 0
                for law in (a, b):
                    assert all(sum(row) == F(1, 2) for row in law.f)
                    assert min(min(row) for mat in [law.f, *law.d] for row in mat) > 0
            for law in (a, b):
                test_bit(law)


def fraction(law):
    return sum(law.pi[0][i]*law.p[i][1-i] for i in (0, 1))


def similarity():
    a = example(F(-1, 4), F(3, 5))
    for t in (F(1, 100), F(1, 2)):
        s = [[1-t, t], [F(0), F(1)]]
        f, *d = [product(inverse(s), m, s) for m in [a.f, *a.d]]
        b = Law(f, d)
        assert product(a.pi, s) == b.pi and eigen(a.p) == eigen(b.p)
        assert fraction(a) != fraction(b)
        accuracy = []
        for i, j, role in tuples((0, 1), repeat=3):
            reports = [(m[role], mat[i][j]) for m, mat in zip(MARKS, d) if m[role] != "-"]
            right = sum(p for bit, p in reports if int(bit) == j)
            accuracy.append(right/sum(p for bit, p in reports))
        assert min(accuracy) > F(1, 2)
        direct = [a.f, *a.d]
        changed = [b.f, *b.d]
        for word in tuples(range(9), repeat=3):
            assert product(a.pi, *(direct[i] for i in word), a.one) == product(
                b.pi, *(changed[i] for i in word), b.one)
        print("shift", t, "changes", fraction(a), fraction(b),
              "min accuracy", min(accuracy), "triples", 9**3)
        if t == F(1, 2):
            assert abs(fraction(a)-fraction(b)) >= F(1, 20)


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Replay with assertions enabled.")
    compare()
    similarity()
    grid(False)
    grid(True)
