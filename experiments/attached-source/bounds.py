"""Upper bounds on the minimum separation at common times. Metres, seconds."""
import sys
from fractions import Fraction as F
from math import ceil, floor, isqrt

from sample import B, C, CLOCK, MU, Q, V, selected

REL = 4  # m/s^2
TIGHT = F(313, 100)
PANEL = (138, 139, 140)
WIDTH = MU*(1+Q)/1000
PARAMETERS = (F(687656, 10**6), F(7932556, 10**6), F(576796, 10**6), 256)


INVERSE = (
    (False, F('3.14340'), F('.67044130'), F('6.92862218'), F('.58904438'), 256),
    (True, F('3.15244'), F('.68246228'), F('6.13111606'), F('.60365864'), 256),
)


RETURN = (
    (False, F('.60809395'), F('4.58559479'), F('.62693433'), 256),
    (True, F('.63784074'), F('4.41632794'), F('.63543641'), 256),
)


def gap(mark):
    a, b = mark
    return (B+Q*b[0]-a[0])/1000


def instant(mark, radius):
    h = gap(mark)+WIDTH
    return 2*radius*F(C, C-V)+C*h+V*abs(h)


def single(p, focal, radius):
    return min((instant(mark, radius), i, mark[0][1]) for i, mark in enumerate(p.marks)
               if mark[0][1] in focal)


def panel(p, focal, radius=TIGHT):
    i, j, k = [p.marks[h] for h in PANEL]
    assert [mark[0][1] for mark in (i, j, k)] == [2185, 2186, 2187]
    assert i[0][1] in focal and j[0][1] not in focal and k[0][1] in focal
    correction = 2*V*MU/1000
    upper = [instant(mark, radius)+correction for mark in (i, k)]
    lower = (C-V)*(abs(gap(j))-WIDTH)-correction
    s, t = [(b[0][0]-a[0][0])/1000 for a, b in ((i, j), (j, k))]
    limit = min(b+q*(n+len(z)-1)*100 for (n, z), (b, q) in zip(p.pressure, CLOCK))
    horizon = (limit-k[0][0])/1000
    assert min(s, t, lower, horizon) > 0
    return s, t, *upper, lower, horizon


def fourth(p, focal, radius):
    mark = p.marks[143]
    assert mark[0][1] == 2189 and mark[0][1] in focal
    assert all(a[1] != 2189 for a, b in p.marks[:143])
    v = (mark[0][0]-p.marks[140][0][0])/1000
    return v, instant(mark, radius)+2*V*MU/1000


def terms(s, t, left, right, u, p, divisions, fixed=0, extra=None):
    """Each tuple gives a weight and the coefficients of n and y."""
    v, W, alpha, beta = extra or (0, 0, 0, 0)
    if fixed:
        left -= fixed
        right -= fixed
        yield fixed, p, 1
    total = s+t
    yield (left+REL*s*s/2)/total, p*t+v*alpha, -u+v*beta
    yield right/total, p*s-(total+v)*alpha, total+u-(total+v)*beta
    step = t/divisions
    for i in range(divisions+1):
        w = step*i
        wt = step/2 if i in (0, divisions) else step
        yield REL*wt/total, -p*s*(t-w)-(s+w)*v*alpha, (u-v*beta)*(s+w)
    if extra:
        assert 0 < u < v
        yield W-fixed+REL*(v-u)**2/2, alpha, beta
        step = u/divisions
        for i in range(divisions+1):
            w = step*i
            wt = step/2 if i in (0, divisions) else step
            yield REL*wt, -(v-w)*alpha, u-w-(v-w)*beta


def certificate(data, u, p, cosine, divisions, fixed=0, extra=None):
    """Majorize each norm by an affine function, verify both endpoints."""
    s, t, left, right, lower, horizon = data
    assert 0 < u <= horizon and p >= 0 and -1 <= cosine <= 1 and divisions >= 1
    constant = -p*lower if extra else REL*u*u/2-p*lower
    linear = F(0)
    for wt, a, b in terms(s, t, left, right, u, p, divisions, fixed, extra):
        assert wt >= 0
        z = a*a+b*b+2*a*b*cosine
        r = F(isqrt(floor(z*10**20))+1, 10**10)
        constant += wt*(r+(a*a+b*b)/r)/2
        linear += wt*a*b/r
    return constant-linear, constant+linear


def show(x):
    return f'{ceil(x*10**9)/10**9:.9f}'


def run(root):
    p, focal = selected(root)
    print('pairs', len(p.marks), 'links', len({m[0][1] for m in p.marks}), 'credited', len(focal))
    print('initial marks', p.pool, 'unique edges', p.matched, 'focal marks',
          sum(a[1] in focal for a, b in p.marks), 'pressure', *(len(z) for k, z in p.pressure))
    print('critical link, mark counts, elapsed matches', *p.key_edges)
    for r in (F(5), F(3), TIGHT):
        v, index, line = single(p, focal, r)
        print('R_m', float(r), 'single_upper_m', show(v), 'index', index, 'a_line', line)
    data = panel(p, focal)
    print('panel s t U V L horizon', *(f'{float(x):.9f}' for x in data))
    z = certificate(data, *PARAMETERS)
    print('u p cos N', *(str(x) for x in PARAMETERS))
    print('endpoints', *map(show, z))
    print('minimum_spacing_upper_m', show(max(z)))
    assert max(z) < 4
    for fixed, r, u, mult, cosine, n in INVERSE:
        z = certificate(panel(p, focal, r), u, mult, cosine, n, r if fixed else 0)
        print('fixed', fixed, 'excluded_R_m', float(r), 'u p cos N', u, mult, cosine, n)
        print('endpoints', *map(show, z))
        assert max(z) < 4
    r = F('3.2')
    v, W = fourth(p, focal, r)
    print('fourth v W', float(v), show(W))
    for fixed, u, mult, cosine, n in RETURN:
        print('fixed', fixed, 'R_m', float(r), 'u p cos N', u, mult, cosine, n)
        for alpha, beta in [(F(0), F(0)), (F('-.001'), F('.0006'))]:
            z = certificate(panel(p, focal, r), u, mult, cosine, n, r if fixed else 0,
                            (v, W, alpha, beta))
            print('alpha beta', alpha, beta, 'endpoints', *map(show, z))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run(sys.argv[1])
