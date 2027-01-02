"""T-4444. Exact population checks with no third-party imports or data."""
from fractions import Fraction as R
from itertools import product
from math import prod


def scaled(numbers, d=1):
    return tuple(R(x, d) for x in numbers)


I = scaled((1, 0, 0, 1))
Z = scaled((0, 0, 0, 0))
ONE = scaled((1, 1, 1, 1))
BASIS = [scaled(int(i == k) for i in range(4)) for k in range(4)]
BITS = (0, 1)


def add(*arrays):
    return tuple(map(sum, zip(*arrays, strict=True)))


def sub(a, b):
    return tuple(u-v for u, v in zip(a, b, strict=True))


def had(*arrays):
    return tuple(map(prod, zip(*arrays, strict=True)))


def multiply(a, *rest):
    """Two by two, in row order."""
    for b in rest:
        a = tuple(sum(a[2*i+k] * b[2*k+j] for k in BITS)
                  for i in BITS for j in BITS)
    return a


def determinant(a):
    x, y, z, t = a
    return x*t-y*z


def inverse(a):
    d = determinant(a)
    x, y, z, t = a
    return t/d, -y/d, -z/d, x/d


def biform_product(a, b):
    """Coefficient ordered by power of r1, then power of s1."""
    out = [R(0)]*9
    for i, j in product(range(4), repeat=2):
        out[3*(i//2+j//2)+(i % 2+j % 2)] += a[i]*b[j]
    return tuple(out)


def equations(x):
    indices = ((1, 6, 2, 5), (1, 6, 4, 3), (1, 7, 3, 5),
               (2, 7, 3, 6), (4, 7, 5, 6))
    return [sub(biform_product(x[i], x[j]), biform_product(x[k], x[l]))
            for i, j, k, l in indices]


def eliminate(rows, width):
    """Rank and reduced rows, optionally with a right hand side."""
    a = [list(row) for row in rows]
    r = 0
    for j in range(width):
        k = next((i for i in range(r, len(a)) if a[i][j]), None)
        if k is None:
            continue
        a[r], a[k] = a[k], a[r]
        a[r] = [v/a[r][j] for v in a[r]]
        for i in range(len(a)):
            if i != r:
                a[i] = [v-a[i][j]*w for v, w in zip(a[i], a[r])]
        r += 1
    return r, a


def solve(columns, rhs):
    n = len(columns)
    assert all(len(c) == n for c in [*columns, rhs])
    rank, rows = eliminate(zip(*columns, rhs), n)
    assert rank == n
    return tuple(row[-1] for row in rows)


def subsets(mask):
    return (t for t in range(1, mask+1) if t & mask == t)


def recover(g, j, no):
    """Inputs only. 'no' maps bit masks to joint no-find tables."""
    union = {s: sub(multiply(inverse(no[s]), g), I) for s in range(1, 8)}
    x = {s: add(*(u if t.bit_count() % 2 else sub(Z, u)
                  for t in subsets(s) for u in [union[t]])) for s in union}
    rows = equations(x)
    rank, _ = eliminate(rows, 9)
    if rank != 5:
        return rank, None, None
    cols = [biform_product(b, x[3]) for b in BASIS]
    w = solve(rows + cols, biform_product(x[1], x[2]))[-4:]
    q = multiply(inverse(g), j)
    p = sub(I, multiply(inverse(add(I, w)), sub(I, q)))
    assert p[0]+p[3] == 1+determinant(p)
    return rank, determinant(p), w


def stationary(a):
    assert a[0]+a[1] == a[2]+a[3] == 1
    return a[2]/(a[1]+a[2]), a[1]/(a[1]+a[2])


def from_left(row, a):
    return tuple(sum(row[i]*a[2*i+j] for i in BITS) for j in BITS)


def sums(a):
    return a[0]+a[1], a[2]+a[3]


def table(left, t, right):
    return tuple(sum(had(from_left(u, t), v)) for u in left for v in right)


def avoid(f, channels, s):
    return had(f, *(sub(ONE, v) for i, v in enumerate(channels) if s >> i & 1))


def direct(p, f, d, channels):
    """Stationary flux of a mark, then first-step recursions in physical states."""
    pi = stationary(p)
    a = [from_left(pi, v) for v in d]
    rate = sum(map(sum, a))
    a = [tuple(x/rate for x in row) for row in a]

    def next_mark(s, rhs):
        b = sub(I, avoid(f, channels, s))
        return solve([(b[0], b[2]), (b[1], b[3])], rhs)

    def back(m, v):
        return tuple(sum(had(m[i:i+2], v)) for i in [0, 2])

    no = {}
    for s in range(1 << len(channels)):
        z = [next_mark(s, sums(m)) for m in d]
        no[s] = table(a, I, z)
    second = [next_mark(0, back(add(*d), next_mark(0, sums(m)))) for m in d]
    return no[0], table(a, I, second), no


def observe(p, f, d, channels):
    assert p == add(f, *d) and min((*f, *d[0], *d[1])) > 0
    assert all(0 < z < 1 for v in channels for z in v)
    station = stationary(p)
    assert from_left(station, p) == station
    a = inverse(sub(I, f))
    m = [multiply(a, v) for v in d]
    q = add(*m)
    w = stationary(q)
    u = [from_left(w, v) for v in m]
    v = [sums(x) for x in m]
    g, j = table(u, I, v), table(u, q, v)
    transfers = {s: multiply(inverse(sub(I, avoid(f, channels, s))), sub(I, f))
                 for s in range(1 << len(channels))}
    no = {s: table(u, t, v) for s, t in transfers.items()}
    assert (g, j, no) == direct(p, f, d, channels)
    assert sum(g) == sum(j) == 1 and all(map(determinant, no.values()))
    vm = (v[0][0], v[1][0], v[0][1], v[1][1])
    target = multiply(inverse(vm), a, f, vm)
    return (g, j, no), (w, m, transfers), target


def check_excess(p):
    pi = stationary(p)
    values = []
    for n in range(3, 9):
        val = R(0)
        for word in product(BITS, repeat=n):
            mass = pi[word[0]]*prod(p[2*i+j] for i, j in zip(word, word[1:]))
            count = sum(i != j for i, j in zip(word, word[1:]))
            val += mass*(count-R(2*sum(word)*(n-sum(word)), n))
        assert val * determinant(p) < 0
        values.append(val)
    print("det(P)", determinant(p), "excess n=3..8", *map(str, values))


MARK = scaled([8, 2, 7, 3], 10)


def labels(p, f):
    first = had(sub(p, f), MARK)
    return first, sub(sub(p, f), first)


def three():
    p = scaled((8, 12, 11, 9), 20)
    f = had(p, scaled((1, 2, 3, 4), 10))
    c = [scaled(x, 10) for x in ((2, 3, 4, 7), (4, 8, 2, 5), (8, 6, 3, 2))]
    obs, _, target = observe(p, f, labels(p, f), c)
    rank, eigen, result = recover(*obs)
    assert rank == 5 and eigen == determinant(p) and result == target
    print("three searches, det(G)", determinant(obs[0]), "rank", rank)
    print("recovered W", *map(str, result))
    check_excess(p)
    constant = [scaled((1, 1, 1, 1), 2)]*3
    obs, _, _ = observe(p, f, labels(p, f), constant)
    assert recover(*obs) == (0, None, None)
    print("repeated constant search, rank 0, abstain")


def words(law, n):
    """Enumerate reports and *exact* sets of channels making a find."""
    w, m, t = law
    all_mask = len(t)-1
    exact = {}
    for seen in t:
        silent = all_mask ^ seen
        exact[seen] = add(t[silent], *(t[silent | s] if s.bit_count() % 2 == 0
                                      else sub(Z, t[silent | s])
                                      for s in subsets(seen)))
    values = []
    for marks in product(BITS, repeat=n):
        for answers in product(t, repeat=n-1):
            v = from_left(w, m[marks[0]])
            for y, a in zip(marks[1:], answers):
                v = from_left(v, multiply(exact[a], m[y]))
            values.append(sum(v))
    assert min(values) > 0 and sum(values) == 1
    return values


def two():
    p = scaled((497, 503, 500, 500), 1000)
    f = scaled((4, 8, 8, 5), 40)
    d = labels(p, f)
    c = [scaled(x, 10) for x in ((4, 2, 4, 8), (7, 2, 3, 8))]
    # Post hoc extension. Derive this mix from the rates and check
    # a perturbation with no equality between the four rates of a channel.
    for a in [c[0], scaled((4001, 2000, 4000, 8000), 10000)]:
        b = c[1]
        h = had(f, a, b)
        delta = [f[j]*f[j+2]*(a[j]-a[j+2])*(b[j]-b[j+2]) for j in BITS]
        t = (delta[1]-h[1])/h[3]
        u = (h[0]+t*h[2])/(h[0]+t*h[2]-t*delta[0])
        l = (u, u*t, R(0), R(1))
        if a == c[0]:
            assert l == scaled((80, 1, 0, 80), 80)
        compare(p, f, d, [a, b], l, a == c[0])


def compare(p, f, d, c, l, original):
    f2 = sub(I, multiply(l, sub(I, f)))
    d2 = [multiply(l, x) for x in d]
    p2 = add(f2, *d2)
    c2 = [had(multiply(l, had(f, x)), tuple(1/z for z in f2)) for x in c]
    assert had(f2, *c2) == multiply(l, had(f, *c))
    obs, law, _ = observe(p, f, d, c)
    obs2, law2, _ = observe(p2, f2, d2, c2)
    assert obs == obs2 and law == law2
    assert determinant(p) < 0 < determinant(p2)
    if not original:
        print("perturbed rates, all operators identical, det(P')", determinant(p2))
        return
    print("two searches, det(G)", determinant(obs[0]))
    print("second sensitivities", *(" ".join(map(str, v)) for v in c2))
    check_excess(p)
    check_excess(p2)
    for n in range(1, 5):
        a = words(law, n)
        assert a == words(law2, n)
        print(n, "reports,", len(a), "equal word probabilities")


if __name__ == "__main__":
    three()
    two()
