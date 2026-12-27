"""Check pairwise timing identities and exact certificates."""
from functools import cache
from itertools import combinations


S = 10**16
T = S//10
R = 15*S//100


def pulse(a, b):
    return [max(0, min(b, (j+5)*T) - max(a, (j-5)*T)) for j in range(15, 76)]


@cache
def verts(d, low=S, high=3*S):
    """Sorted rectangle endpoints via generic two-line determinants."""
    lines = [(1, 1, 2*d+k*T) for k in (57, 63)] + [(-1, 1, low), (-1, 1, high)]
    lines += [(x, 1-x, k*T) for x in (0, 1) for k in range(10, 81)]
    points = set()
    for (x, y, z), (p, q, r) in combinations(lines, 2):
        det = x*q-y*p
        if det:
            a = (z*q-y*r)//det
            b = (x*r-z*p)//det
            assert x*a+y*b == z and p*a+q*b == r
            if low <= b-a <= high and abs(a+b-6*S-2*d) <= 2*R:
                points.add((a, b))
    assert points
    return [pulse(a, b) for a, b in sorted(points)]


def controls(p):
    return ([[S]*61, [j*T for j in range(15, 76)]] +
            [pulse(3*S-k*T, 3*S+k*T) for k in range(5, 16)] +
            [pulse(p+2*S, p+4*S)])


def decode(pairs, n, nonnegative=False):
    out = [0]*n
    for i, x in pairs:
        assert type(i) is int and 0 <= i < n and out[i] == 0
        assert type(x) is int and x != 0 and (not nonnegative or x > 0)
        out[i] = x
    return out


def dot(x, y):
    return sum(a*b for a, b in zip(x, y, strict=True))


def legal(a, b):
    return a.tag == b.tag and a.n == b.n and abs(a.s-b.s) > 18


def nuisance(a, b):
    """One allowed pulse on one call is already in the nuisance space."""
    return any(abs(c.d-p) <= R for c in (a, b) for p in (0, a.p, b.p))


def exchange(a, b):
    """Swap the right endpoints of two protected two-second dips."""
    for p, q in combinations((0, a.p, b.p), 2):
        if abs(p-q) <= S and any(abs(2*c.d-p-q) <= 2*R for c in (a, b)):
            return True
    return False


def interpolated(a, b):
    """Two distinct paces in one .1 s cell span all pace pulses in that cell."""
    x, y = sorted((a.p, b.p))
    left = (x//T)*T
    return (x < y <= left+T and
            any(left-R <= arm.d <= left+T+R for arm in (a, b)))


def split(a, b):
    """A two-second pace pulse can equal the sum of two one-second target pulses."""
    x, y = sorted((a.d, b.d))
    return any(abs(x-p+S//2) <= R and abs(y-p-S//2) <= R for p in (a.p, b.p))


def basis(a, b):
    return controls(a.p)+[controls(b.p)[-1]]


def check_row(a, b, cert, left=(S, 3*S)):
    """Integer lower bound for the two-sided decision on a difference."""
    assert legal(a, b)
    row = decode(cert, 61)
    norm = sum(map(abs, row))
    assert norm > 0 and all(dot(row, v) == 0 for v in basis(a, b))
    least = min(dot(row, v) for v in verts(a.d, *left) + verts(b.d))
    assert 10**8 * least >= 10001*norm*S
    return least/(norm*S)
