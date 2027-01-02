"""Lower bounds from instantaneous distances, speed and acceleration."""
import sys
from fractions import Fraction as F
from math import lcm

from sample import CLOCK, C, V, MU, selected

A = 2  # m/s^2
ZERO = (F(0), ())


def caps(g, width, mu, one_sided=False):
    """g and errors in ms. Return mm."""
    h = g + width
    L = max(0, (C-V)*((-g if one_sided else abs(g))-width)-2*V*mu)
    G = C*h+V*abs(h)+2*V*mu
    return F(L), F(G), max(F(0), -(C-V)*h)


def constraints(p, focal, mu=MU, extra=0, shift=0, drop=None, one_sided=False, clock=CLOCK):
    """Integer rescaling for all triples. Radius terms in mm."""
    B, Q = clock[1]
    rows = []
    single = ZERO
    for i, (a, b) in enumerate(p.marks):
        if a[1] == drop:
            continue
        L, G, radius = caps(B+Q*b[0]+shift-a[0], mu*(1+Q)+extra, mu, one_sided)
        rows.append((a[0], i, L, G, a[1] in focal))
        if a[1] in focal and radius > single[0]:
            single = radius, (i,)
    tick = lcm(*(t.denominator for t, *_ in rows))
    unit = lcm(tick**2*1000, *(d.denominator for _, _, L, G, _ in rows for d in (L, G)))
    obs = [(int(t*tick), i, int(L*unit), int(G*unit), flag) for t, i, L, G, flag in rows]
    anchors = sorted((t, i, G) for t, i, _, G, flag in obs if flag)
    speed = 2*V*unit//tick
    accel = A*unit//(1000*tick**2)
    fast, indices = 0, ()
    num, den, triple = 0, 1, ()
    floor_G = min(g for _, _, g in anchors)

    for t, j, L, _, _ in obs:
        for u, i, g in anchors:
            gap = L-g-speed*abs(t-u)
            if gap > fast:
                fast, indices = gap, (i, j)
        left = [(t-u, i, g) for u, i, g in anchors if u < t]
        right = [(u-t, i, g) for u, i, g in anchors if u > t]
        for x, i, gi in reversed(left):
            for y, k, gk in right:
                margin = L-accel*x*y
                if margin <= floor_G:
                    break
                value = margin*(x+y)-y*gi-x*gk
                if value*den > num*(x+y):
                    num, den, triple = value, x+y, (i, j, k)
    scale = F(C-V, 2*C*unit)
    return single, (fast*scale, indices), (F(num, den)*scale, triple)


def score(p, focal, **args):
    return max(constraints(p, focal, **args))


def shift_bracket(p, focal):
    def fails(delta):
        return score(p, focal, shift=delta)[0] > 3000
    lo, hi = F(0), F(10)
    if not fails(lo):
        return F(0), F(0)
    if fails(hi):
        return None
    while hi-lo > F(1, 10**4):
        mid = (lo+hi)/2
        if fails(mid):
            lo = mid
        else:
            hi = mid
    return lo, hi


def critical(p, radius, indices):
    """Post hoc algebra for the binding triple, with the primary signs only."""
    B, Q = CLOCK[1]
    i, j, k = [p.marks[n] for n in indices]
    u, v, w = [a[0] for a, b in (i, j, k)]
    g = [B+Q*b[0]-a[0] for a, b in (i, j, k)]
    x, y = v-u, w-v
    width = MU*(1+Q)
    G1, L, G2 = (caps(d, width, MU)[q] for d, q in zip(g, (1, 0, 1)))
    upper = F(2*C*3000, C-V)+(y*G1+x*G2)/(x+y)+A*x*y/1000
    residual = L-upper
    assert residual == (radius-3000)*F(2*C, C-V) > 0
    accel = A+residual*1000/(x*y)
    # Increasing mu makes L fall by (C-V)(1+Q)+2V per ms and
    # raises both G by (C+V)(1+Q)+2V per ms while signs persist.
    limit = MU+residual/(2*C*(1+Q)+4*V)
    assert min(g[0], g[2])+width > 0
    assert g[1]+limit*(1+Q) < 0 and caps(g[1], limit*(1+Q), limit)[0] > 0
    print('chord times_s', float(x/1000), float(y/1000))
    print('peak lower_upper_at_3m_margin_m',
          *(f'{float(d/1000):.9f}' for d in (L, upper, residual)))
    print('this chord alone reaches 3m at accel_m_s2', f'{float(accel):.9f}',
          'or mu_ms', f'{float(limit):.9f}')


def describe(p, focal):
    count = sum(a[1] in focal for a, _ in p.marks)
    lines = sorted({a[1] for a, b in p.marks})
    print('pool', p.pool, 'matched', p.matched, 'retained', len(p.marks), 'series', len(lines))
    print('positive links', len(focal), 'pairs', count, 'pressure', *(len(z) for k, z in p.pressure))
    print('key link, sizes, raw elapsed edges', *p.key_edges)
    for label, args in [('direct', {}), ('extra_b', dict(extra=F(15, 100))), ('wide', dict(mu=F(1))),
                        ('indirect_b', dict(one_sided=True)), ('without_2186', dict(drop=2186))]:
        print(label)
        for kind, (r, indices) in zip(('self', 'speed', 'chord'), constraints(p, focal, **args)):
            print(kind, f'{float(r)/1000:.9f}', 'indices', indices, 'a_line_ordinal',
                  *(p.marks[i][0][1:] for i in indices))
    r, ids = score(p, focal)
    critical(p, r, ids)
    affected = {p.marks[i][0][1] for i in ids}
    print('single deletions unchanged outside', sorted(affected))
    for line in sorted(affected):
        val, idx = score(p, focal, drop=line)
        print('drop', line, f'{float(val)/1000:.9f}', idx)
    bracket = shift_bracket(p, focal)
    print('intercept_shift_ms', *(str(d) for d in bracket or []))
    if bracket:
        print('shift endpoints', *(f'{float(d):.9f}' for d in bracket))
        print('radius endpoints', *(f'{float(score(p, focal, shift=d)[0])/1000:.9f}' for d in bracket))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    describe(*selected(sys.argv[1]))
