"""Exact population inversion. See README.md for assumptions and table layout.

Use rational entries, not fitted tables or binary floats. A passed check is
necessary only. It cannot certify the latent observation mechanism.
"""
from fractions import Fraction as R


def require(ok, why):
    if not ok:
        raise ValueError(why)


def mat(rows):
    a = tuple(tuple(R(v) for v in row) for row in rows)
    require(a and all(len(r) == len(a) for r in a), "need a nonempty square")
    return a


def eye(n):
    return mat([[int(i == j) for j in range(n)] for i in range(n)])


def cells(a):
    return tuple(x for row in a for x in row)


def add(*args):
    return mat([[sum(v) for v in zip(*rows, strict=True)]
                for rows in zip(*args, strict=True)])


def scale(k, a):
    return mat([[k * x for x in row] for row in a])


def sub(a, b):
    return add(a, scale(-1, b))


def mul(a, b, *rest):
    ab = mat([[sum(x * y for x, y in zip(row, col, strict=True))
               for col in zip(*b)] for row in a])
    return mul(ab, *rest) if rest else ab


def inv(a):
    n = len(a)
    x = [list(r + e) for r, e in zip(a, eye(n))]
    for j in range(n):
        i = next((i for i in range(j, n) if x[i][j]), None)
        require(i is not None, "singular table")
        x[i], x[j] = x[j], x[i]
        x[j] = [v / x[j][j] for v in x[j]]
        for k in range(n):
            if k != j:
                x[k] = [u - x[k][j] * v for u, v in zip(x[k], x[j])]
    return mat([r[n:] for r in x])


def ratio(num, den):
    """Test proportionality without requiring a nonsingular denominator."""
    p, q = cells(num), cells(den)
    i = max(range(len(q)), key=lambda k: abs(q[k]))
    require(q[i], "no information from this channel")
    r = p[i] / q[i]
    require(num == scale(r, den), "inconsistent calibration")
    return r


def inside(*args):
    return all(x >= 0 for a in args for x in cells(a))


def trace(a):
    return sum(row[i] for i, row in enumerate(a))


def effect(h, q):
    """λ for two roles. The matrix arguments are in the same mark basis."""
    require(len(q) == 2, "one switching sign here requires two roles")
    return trace(mul(inv(add(eye(2), h)), add(q, h))) - 1


def solve(pair, skip, no_a, no_b, neither):
    """Use one common full-rank block.

    pair and skip use lag 1 and 2. Each no-find entry is a joint
    probability on the original denominator, for the same lag-1 endpoints.
    A is the homogeneous channel. Returns an adjacency table, the recovered
    sensitivity, and the true transition in observable coordinates.
    """
    g, j, na, nb, nu = map(mat, (pair, skip, no_a, no_b, neither))
    n = len(g)
    require(all(len(t) == n for t in (j, na, nb, nu)), "different blocks")
    require(inside(j, nu, sub(na, nu), sub(nb, nu),
                   add(g, nu, scale(-1, na), scale(-1, nb))),
            "negative observable cell")
    require(max(sum(cells(g)), sum(cells(j))) <= 1, "mass above one")
    i = eye(n)
    q = mul(inv(g), j)
    la, lb, lu = [sub(mul(inv(t), g), i) for t in (na, nb, nu)]
    a = ratio(sub(add(la, lb), lu), lb)
    require(0 < a <= 1, "invalid sensitivity")
    h = scale(1 / a, la)
    r = inv(add(i, h))
    adj = mul(g, r)
    require(inside(adj, sub(nu, adj)), "adjacency inconsistent with checks")
    p = mul(r, add(q, h))
    return dict(a=a, adjacent=adj, P=p, Q=q, H=h, A=la, B=lb, U=lu)


def robust_sign(q, la, lb, lu, low=R(1, 2), high=R(2)):
    """Sufficient sign check for homogeneous but dependent channels.

    δ = P(A and B on one miss)/(a b). Does not certify existence.
    Return the compatible scale interval, numerator range and decision.
    """
    require(len(q) == 2 and 0 < low <= high, "check dimension and bounds")
    beta = ratio(lb, la)
    gamma = ratio(sub(add(la, lb), lu), la)
    require(0 < gamma <= min(1, beta), "inconsistent or zero overlap")
    lo = max(1 + beta - gamma, low * beta / gamma)
    hi = high * beta / gamma
    require(lo <= hi, "no feasible scale")
    def det(m):
        return m[0][0]*m[1][1] - m[0][1]*m[1][0]

    def f(t):
        return det(add(q, scale(t, la)))

    b2 = det(la)
    b1 = f(1) - f(0) - b2
    pts = [lo, hi]
    if b2 and lo < -b1/(2*b2) < hi:
        pts.append(-b1/(2*b2))
    left, right = min(map(f, pts)), max(map(f, pts))
    answer = "changes" if right < 0 else "repeats" if left > 0 else "abstain"
    return (lo, hi), (left, right), answer
