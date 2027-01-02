"""T-4547. Exact synthetic model and all-subset silence probabilities.

The benchmark rows and reciprocal shifts follow T-4506.
Standard library only. Indices 0, 1 name procedures A, B.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product

I = (0, 1)
CELLS = tuple(product(I, repeat=2))
PAIRS = ((0, 0), (0, 1), (1, 1))


def matrix(f):
    return tuple(tuple(f(i, j) for j in I) for i in I)


def data(nums, d):
    return matrix(lambda i, j: F(nums[2*i+j], d))


ID = data([1, 0, 0, 1], 1)
ZERO = data([0]*4, 1)


def mul(a, *rest):
    for b in rest:
        a = matrix(lambda i, j: a[i][0]*b[0][j] + a[i][1]*b[1][j])
    return a


def add(*terms):
    return matrix(lambda i, j: sum(x[i][j] for x in terms))


def minus(a, b):
    return matrix(lambda i, j: a[i][j] - b[i][j])


def inverse(a):
    (u, v), (w, x) = a
    z = u*x - v*w
    return ((x/z, -v/z), (-w/z, u/z))


def stationary(p):
    assert all(sum(row) == 1 for row in p)
    z = p[0][1] + p[1][0]
    return (p[1][0]/z, p[0][1]/z)


def scale(a, b):
    return matrix(lambda i, j: a[i]*b[i][j])


def times(arrays, searches):
    out = matrix(lambda i, j: F(1))
    for k in searches:
        out = matrix(lambda i, j: out[i][j] * arrays[k][i][j])
    return out


@dataclass(frozen=True)
class Model:
    f: tuple
    d: tuple
    natural: tuple
    planted: tuple
    b: tuple  # reciprocal survival of alarm
    blind: tuple = ZERO  # included within f, only for dependent sensitivity check

    def check(self):
        assert all(m[i][j] > 0 for m in (self.f, *self.d) for i, j in CELLS)
        assert all(0 <= self.blind[i][j] < self.f[i][j] for i, j in CELLS)
        assert all(0 < a[i][j] < 1 for a in (*self.natural, *self.planted) for i,j in CELLS)
        assert all(x >= 1 for x in self.b)
        stationary(self.p)

    @property
    def p(self):
        return add(self.f, *self.d)

    @property
    def rate(self):
        pi = stationary(self.p)
        return sum(pi[i]*self.p[i][1-i] for i in I)

    @property
    def lam(self):
        return self.p[0][0] - self.p[1][0]

    def failures(self, a):
        return tuple(matrix(lambda i,j: self.b[k]*(1-a[k][i][j])) for k in I)

    def swapped(self):
        def rev(x):
            return matrix(lambda i,j: x[1-i][1-j])
        return Model(rev(self.f), *(tuple(map(rev, g)) for g in
                                    (self.d,self.natural,self.planted)), self.b, rev(self.blind))


def benchmark(name="boundary", alarms=True, shift=F(0), order=(0,1)):
    p = data([8,12,11,9], 20)
    f = data([8,36,33,36], 200)
    split = data([8,2,7,3], 10)
    if name == "boundary":
        p = data([1]*4, 2)
    if name == "double":
        p = data([8,2,2,8], 10)
        f = data([736,10,10,736], 1000)
        split = data([9,5,5,1], 10)
    sens = [data(x,10) for x in ([2,3,4,7],[4,8,2,5],[8,6,3,2])]
    b = [F(q, q-int(alarms)) for q in (10,5,4)]
    row = [1 + shift/(b[0]*sens[0][i][i]) for i in I]
    g = minus(ID, scale(row, minus(ID, f)))
    total = scale(row, minus(p, f))
    d0 = matrix(lambda i,j: total[i][j]*split[i][j])
    new = [b[0]+shift,b[1],b[2]]

    def response(k,i,j):
        e = b[k]*(1-sens[k][i][j])
        if i == j:
            e = (new[k] - row[i]*(b[k]-f[i][i]*e))/g[i][i]
        return 1 - e/new[k]

    a = tuple(matrix(lambda i,j: response(k,i,j)) for k in order)
    return Model(g, (d0,minus(total,d0)), a, a, tuple(new[k] for k in order))


def factors(model, searches):
    b = F(1)
    for k in searches:
        b *= model.b[k]
    u = times(model.failures(model.natural), searches)
    v = times(model.failures(model.planted), searches)
    visible = minus(model.f, model.blind)
    k = matrix(lambda i,j: b*(ID[i][j]-model.blind[i][j])-visible[i][j]*u[i][j])
    j = tuple(matrix(lambda i,j: t[i][j]*v[i][j]) for t in model.d)
    return k, j


def observables(model):
    m = [mul(inverse(minus(ID, model.f)), t) for t in model.d]
    w = stationary(add(*m))
    u = matrix(lambda i,j: sum(w[h]*m[i][h][j] for h in I))
    v = matrix(lambda i,j: sum(m[j][i]))
    return u, v


def quiet(model, searches, word):
    u, v = observables(model)
    k, j = factors(model, searches)
    inv = inverse(k)
    for x in word:
        u = mul(u, inv, j[x])
    return mul(u, inv, minus(ID, model.f), v)


def table(model, menu):
    """Input tables. One entry per all-quiet subset and hidden word."""
    model.check()
    return {(s,w):quiet(model,s,w)
            for s in [(),(0,),(1,), *menu] for w in ([(),(0,),(1,)] if len(s)<=1 else [()])}


def exact_answers(model, searches, word):
    """Use inclusion-exclusion to recover every bit pattern."""
    length = len(searches)
    answers = {}
    for found in range(1 << length):
        value = ZERO
        for keep in range(1 << length):
            if keep & ~found:
                continue
            s = tuple(k for a,k in enumerate(searches) if not ((found ^ keep) >> a) & 1)
            q = quiet(model, s, word)
            value = (minus if keep.bit_count()%2 else add)(value,q)
        answers[found] = value
    return answers
