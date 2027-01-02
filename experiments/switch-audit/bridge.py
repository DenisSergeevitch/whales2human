"""Finite sign and a separate path-sum check. Python 3.12, standard library."""
from fractions import Fraction as F
from itertools import product
from math import prod

BITS = (0, 1)
PAIRS = tuple(product(BITS, repeat=2))


def score(word):
    n = len(word)
    a = sum(word)
    changes = sum(x != y for x, y in zip(word, word[1:]))
    return changes - F(2*a*(n-a), n)


def finite_test():
    checked = 0
    for a, b in product([F(i, 5) for i in range(1, 6)], repeat=2):
        trans = ((1-a, a), (b, 1-b))
        pi = (b/(a+b), a/(a+b))
        k = 1-a-b
        for n in range(1, 10):
            obs = F()
            for word in product(BITS, repeat=n):
                weight = pi[word[0]] * prod(trans[i][j] for i, j in zip(word, word[1:]))
                obs += weight * score(word)
            # Compare each true edge with all possible separations in a shuffle.
            target = 4*pi[0]*pi[1]/n * sum(
                (n-d)*(k**d-k) for d in range(2, n))
            assert obs == target
            assert (obs > 0)-(obs < 0) == ((k < 0)-(k > 0) if n > 2 else 0)
            checked += 1
    print("fixed-length cases", checked)
    for p in (F(1, 3), F(2, 3)):
        out = []
        for required in (0, 3, 1):
            num, den = F(), F()
            for w in product(BITS, repeat=4):
                s = sum(i != j for i, j in zip(w, w[1:]))
                if s == required:
                    weight = p**s * (1-p)**(3-s) / 2
                    num += weight*score(w)
                    den += weight
            out.append((str(den), str(num/den)))
        print("p", p, "selected (probability, mean E) at 0,3,1 changes", out)


def marks(i, j):
    # Order: two left-only, two right-only, four joint (00,01,10,11).
    l, r, both = 1+2*j+i, 2+i, 3+2*i+j
    p = (F(3, 4), F(1, 4)) if j == 0 else (F(1, 4), F(3, 4))
    weights = [w*v for w in (l, r) for v in p]
    for left, right in PAIRS:
        weights.append(both*F((2, 3, 9)[int(left == j)+int(right == j)], 17))
    assert sum(weights) == l+r+both
    return [v/sum(weights) for v in weights]


def separate(a, b, miss, lab):
    """Enumerate hidden path masses by the number of silent steps.

    Start at a random true transition conditioned on a detection.
    No matrix inversion, fitted chain or eigenvectors of the kept list.
    """
    t = ((1-a, a), (b, 1-b))
    pi = (b/(a+b), a/(a+b))
    keep = {(i, j): t[i][j]*(1-miss[i, j]) for i, j in PAIRS}
    first = {(i, j): pi[i]*keep[i, j] for i, j in PAIRS}
    total = sum(first.values())
    n = len(lab[0, 0])
    means = [sum(first[z]*lab[z][x] for z in PAIRS)/total for x in range(n)]
    zero = {z: [p-m for p, m in zip(lab[z], means)] for z in PAIRS}
    # Probability of reaching j after exactly h unreported steps from i,
    # summed through h = 64. Missing tail ≤ 2^-65 per gap.
    reach = {}
    for i in BITS:
        mass = [F(i == j) for j in BITS]
        reach[i, 0] = reach[i, 1] = F()
        for h in range(65):
            for j in BITS:
                reach[i, j] += mass[j]
            mass = [sum(mass[r]*t[r][s]*miss[r, s] for r in BITS) for s in BITS]
        assert sum(mass) <= F(1, 2**65)
    def gap(vec):
        return [sum(reach[i, j]*vec[j] for j in BITS) for i in BITS]
    def detected(vec):
        return [sum(keep[i, j]*vec[j] for j in BITS) for i in BITS]
    answers = []
    for y in range(n):
        next_true = [sum(keep[i, j]*zero[i, j][y] for j in BITS) for i in BITS]
        next_seen = gap(next_true)
        after_one = gap(detected(next_seen))
        for x in range(n):
            def cross(vec):
                return sum(first[i, j]*zero[i, j][x]*vec[j] for i, j in PAIRS)/total
            g, c, d = map(cross, (next_seen, after_one, next_true))
            err = abs((a+b)*g*g+(c-g)*d)
            assert err < F(1, 10**14)
            answers.append((g, c, d, err))
    return answers


def moment_test():
    labels = {z: marks(*z) for z in PAIRS}
    rows = []
    for a, b in product((F(1, 4), F(3, 4)), repeat=2):
        for spec in ((1, 2, 2, 1), (2, 1, 1, 2), (2, 2, 2, 2)):
            miss = dict(zip(PAIRS, [F(i, 4) for i in spec]))
            rows.extend(separate(a, b, miss, labels))
    # Distinguish a zero contrast from failing the undivided equation.
    print("path comparisons", len(rows), "g within tail of zero",
          sum(abs(r[0]) <= F(1, 2**65) for r in rows),
          "largest residual", format(float(max(r[3] for r in rows)), ".3g"))
    # The same mark law and the same chance of a missed start.
    for p, same_miss, other_miss in [(F(3,8), F(9,20), F(1,20)),
                                       (F(11,16), F(1,5), F(3,10))]:
        miss = {(i, j): (other_miss/p if i != j else same_miss/(1-p))
                for i, j in PAIRS}
        # For these two examples each hidden row sums to 1/2.
        labs = {(i, j): [F(3,4) if j else F(1,4)] for i, j in PAIRS}
        (g, c, d, err), = separate(p, p, miss, labs)
        print("change", p, "g,c,d", *(round(float(x), 9) for x in (g, c, d)),
              "recovered lambda", round(float(1+(c-g)*d/g**2), 8))


if __name__ == "__main__":
    finite_test()
    moment_test()
