"""T-4030. Joint calibration, memory, directional audits and sharpness."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from math import prod
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from marks import inversion

STATES = tuple(product((0, 1), repeat=2))  # X, Y
BITS = STATES                              # left, right
P = (F(12, 25), F(13, 25))
Q = F(13, 25)
ERROR = F(1, 20)
REPAIR = F(9, 10)
LEFT = (F(3, 5), F(4, 5))
RIGHT = ((F(1, 2), F(1, 2)), (F(2, 5), F(3, 5)))


def mass(state):
    x, y = state
    return (ERROR if x != y else 1 - ERROR) / 2


def transition(s, t, p):
    x, y = s
    u, v = t
    single = REPAIR if x != y else REPAIR * ERROR / (1 - ERROR)
    both = (p + Q - single) / 2
    return {(1, 1): both, (1, 0): p - both, (0, 1): Q - both,
            (0, 0): 1 - p - Q + both}[x ^ u, y ^ v]


def chain(p):
    m = {(s, t): transition(s, t, p) for s in STATES for t in STATES}
    assert min(m.values()) > 0
    for s in STATES:
        assert sum(m[s, t] for t in STATES) == 1
        assert sum(m[t, s] * mass(t) for t in STATES) == mass(s)
        for i, rate in enumerate((p, Q)):
            assert sum(m[s, t] for t in STATES if t[i] != s[i]) == rate
    return m


def detector(y, right):
    a, b = LEFT[y], right[y]
    return {(l, r): (a if l else 1-a) * (b if r else 1-b) for l, r in BITS}


def calibration(d):
    joint = {(x, y, l, r): mass((x, y)) * d[y][l, r]
             for x, y in STATES for l, r in BITS}
    assert min(joint.values()) > 0 and sum(joint.values()) == 1
    cov = []
    for x in (0, 1):
        tab = {(l, r): 2 * sum(joint[x, y, l, r] for y in (0, 1))
               for l, r in BITS}
        cov.append(tab[1, 1] * tab[0, 0] - tab[0, 1] * tab[1, 0])
        assert sum(joint[x, 1-x, l, r] for l, r in BITS) == ERROR / 2
    coverage = sum(v for (_, _, l, r), v in joint.items() if l or r)
    return joint, coverage, cov


def triples(m, d):
    observed = defaultdict(F)
    memory = []
    for a, b, c in product(STATES, repeat=3):
        path = mass(a) * m[a, b] * m[b, c]
        for z in product(BITS, repeat=3):
            pairs = tuple(zip((a, b, c), z))
            w = path * prod(d[y][bit] for (_, y), bit in pairs)
            # Zero for a miss. 1..3 encode the sensors for Y=0, 4..6 for Y=1.
            word = tuple(3*y + 2*l + r if l or r else 0
                         for (_, y), (l, r) in pairs)
            observed[word] += w
            if a[0] == b[0] == c[0] == 0:
                i, j, k = a[1], b[1], c[1]
                memory.append((w, (j, k), (word[1] == 0, word[2] == 0),
                               (i ^ j, j ^ k)))
    assert len(observed) == 7**3 and sum(observed.values()) == 1
    total = sum(row[0] for row in memory)
    cov = []
    for col in (1, 2, 3):
        def moment(func):
            return sum(row[0]*func(*row[col]) for row in memory)/total
        cov.append(moment(lambda a, b: a*b) -
                   moment(lambda a, b: a)*moment(lambda a, b: b))
    assert all(cov)
    return observed, cov


def endpoints(m, d, p):
    keep = [1 - row[0, 0] for row in d]
    tables = [defaultdict(F), defaultdict(F)]
    corrected = [F(0), F(0)]
    raw = [F(0), F(0)]
    norm = F(0)
    for (s, t), step in m.items():
        x, y = s
        u, v = t
        for i, j in product(BITS[1:], repeat=2):
            w = mass(s) * step * d[y][i] * d[v][j]
            norm += w
            for side, (truth, assigned) in enumerate(((x, v), (u, y))):
                tables[side][truth, y, v, i, j] += w
                if truth != assigned:
                    raw[side] += w
                    corrected[side] += w / (keep[y] * keep[v])
    for tab in tables:
        assert sum(tab.values()) == norm
    assert corrected == [ERROR + (1-2*ERROR)*f for f in (Q, p)]
    print("eligible", norm, "raw early late", *(v/norm for v in raw),
          "weighted early late", *corrected)
    return tables


def bound(p, q):
    low = abs(p-q)
    high = min(p+q, 2-p-q)
    return low / (low + high)


def compatible(q, e):
    k = 1-2*e
    return max(k*q, (q-2*e)/k), min(q/k, k*q+2*e)


def grid():
    # Enumerate both 2 x 2 tables of flip probabilities in integer tenths.
    pair_count = tested = unique = 0
    for p, q in product(range(1, 10), repeat=2):
        singles = []
        for joint in product(range(11), repeat=4):
            a, b, c, d = joint
            if sum(joint) == 10 and c+d == p and b+d == q:
                singles.append(b+c)
        rates = []
        for enter, leave in product(singles, repeat=2):
            tested += 1
            if enter+leave:
                unique += 1
                rates.append(F(enter, enter+leave))
        assert min(rates) == bound(F(p, 10), F(q, 10))
        for j in range(1, 5):
            x, y, z = F(p, 10), F(q, 10), F(j, 10)
            lo, hi = compatible(y, z)
            assert (lo < x < hi) == (z > bound(x, y))
        pair_count += 1
    print("grid p,q", pair_count, "kernel pairs", tested,
          "unique disagreement mass", unique)


def main():
    if not __debug__:
        raise SystemExit("Run without -O to check the assertions.")
    print("open interval for p", *compatible(Q, ERROR))
    worlds = [chain(p) for p in P]
    for p, m in zip(P, worlds):
        print("p", p, "q", Q, "infimum error", bound(p, Q))
        for s in STATES:
            print(*[m[s, t] for t in STATES])
    for right in RIGHT:
        d = [detector(y, right) for y in (0, 1)]
        print("right", *right)
        joint, coverage, cov = calibration(d)
        print("calibration cells", len(joint), "coverage", coverage,
              "detector covariance given X", *cov)
        assert coverage >= F(4, 5)
        assert cov == [ERROR*(1-ERROR)*(LEFT[1]-LEFT[0])*(right[1]-right[0])]*2
        words, audits = [], []
        for p, m in zip(P, worlds):
            w, mem = triples(m, d)
            words.append(w)
            print("p", p, "conditional covariances (label, miss, change)", *mem)
            audits.append(endpoints(m, d, p))
        assert words[0] == words[1]
        assert audits[0][0] == audits[1][0] and audits[0][1] != audits[1][1]
        print("equal observed triples", len(words[0]), "equal early audit cells",
              len(audits[0][0]))
        inversion(Q, d)
    grid()


if __name__ == "__main__":
    main()
