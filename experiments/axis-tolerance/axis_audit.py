"""T-3808. Independent chord, pressure and timing checks using the T-3495 selection.

Reuse only sample.py from the parent. Times and widths below are in seconds.
Triple calculations use integer dots, exact fractions and directed square roots.
"""
from fractions import Fraction as F
from pathlib import Path
from itertools import combinations
from math import isqrt, lcm
import json
import sys

import numpy as np
from scipy.io import loadmat
from scipy.interpolate import BSpline

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent/'attached-source'
sys.path.insert(0, str(PARENT))
import sample

SCALE = 10**18
EARLY = F(1, 2000) + F(5, 1495)
LATE = F(5, 1505) - F(1, 2000)
WIDTH = EARLY - LATE


def circle(angle):
    """sin and cos at the given binary64, truncated before degree 66.

    Taylor errors at most 4**66 / 66! < 1e-50, so each of five times
    a sine or product differs by less than 1e-47 from the exact value.
    """
    x = F.from_float(float(angle))
    assert abs(x) <= 4
    sine, cosine = F(0), F(0)
    term = F(1)
    for k in range(0, 66, 2):
        cosine += term
        term = term*x/(k+1)
        sine += term
        term = -term*x/(k+2)
    return sine, cosine


def directions(raw, marks, shift):
    vectors = []
    for a, _ in marks:
        index = round(a[0]/100) + shift
        s, c = circle(raw['pitch'][index])
        y, x = circle(raw['head'][index])
        # Euclidean error below one unit on this scale, even after rounding.
        vectors.append(tuple(round(5*SCALE*t) for t in (c*x, c*y, s)))
    return vectors


def dot(u, v):
    return sum(x*y for x, y in zip(u, v))


def gap(a, b, c, p, q, w):
    """Outward lower sqrt of the chord minimum, in SCALE units.

    Work with the residual at the nominal fraction. The middle fraction
    can shift by ±w/(p+q), so project this residual on a symmetric segment.
    """
    d = tuple(z-x for x, z in zip(a, c))
    y = tuple((p+q)*mid-q*x-p*z for x, mid, z in zip(a, b, c))
    d2 = dot(d, d)
    h = dot(y, d)
    y2 = dot(y, y)
    if abs(h) >= w*d2:
        r2 = y2 + w*w*d2 - 2*w*abs(h)
    else:
        r2 = (y2*d2-h*h)//d2
    return max(0, isqrt(r2)//(p+q)-2)


def triples(marks, vectors):
    time = [a[0]/1000 for a, _ in marks]
    label = [a[1] for a, _ in marks]
    den = lcm(WIDTH.denominator, *(x.denominator for x in time))
    t = [int(x*den) for x in time]
    w = int(WIDTH*den)
    denom = 2*SCALE*den**2
    rows = []
    for i, j, k in combinations(range(len(t)), 3):
        p, q = t[j]-t[i], t[k]-t[j]
        assert min(p, q)>w
        dist = gap(vectors[i], vectors[j], vectors[k], p, q, w)
        excess = dist*den**2 - 2*SCALE*(p+w)*(q+w)
        rows.append((excess, i, j, k))
    assert len(rows) == 54740
    for scope, scores in [('consecutive', [r for r in rows if r[3]-r[1] == 2]),
                          ('all', rows)]:
        a, i, j, k = max(scores)
        omitted = [max(x for x,r,s,u in scores if b not in (label[r], label[s], label[u]))
                   for b in sorted(set(label))]
        print(scope, len(scores), 'positive', sum(x>0 for x,*_ in scores),
              'delta', f'{a/denom:.12f}', 'ranks', (i+1, j+1, k+1), 'lines',
              [label[r] for r in (i, j, k)], 'omit', f'{min(omitted)/denom:.12f}', f'{max(omitted)/denom:.12f}')
    for cap in (4, 12):
        bad = []
        for i in range(len(t)-2):
            p, q = t[i+1]-t[i], t[i+2]-t[i+1]
            d = gap(*vectors[i:i+3], p, q, w)
            if 2*(d-SCALE//10**6)*den**2 > cap*SCALE*(p+w)*(q+w):
                bad.append(i)
        print('cap', cap, 'fails', len(bad), 'series', len({label[i] for i in bad}))


def pressure(data, marks, vectors):
    """Upper bound on A's depth at emission via pressure, speed or acceleration.

    Also compute the tighter spherical-cap distance. After finding the
    greatest available depth, the horizontal radius on the boundary is
    fixed by the 5 m condition, so the two-dimensional aligned solution
    attains the closest distance to that cap for the proxy alone.
    """
    k0, depth = data.pressure[0]
    z = [F(1) + d/1000 for d in depth]
    cones, chords = [], []
    for a, _ in marks:
        t = a[0]/1000
        lo, hi = t-EARLY, t-LATE
        cones.append(min(x+5*max(abs(lo-F(i,10)), abs(hi-F(i,10)))
                         for i,x in enumerate(z, k0)))
        best = []
        for k in range(int(lo*10), int(hi*10)+1):
            left = z[k-k0]
            slope = 10*(z[k-k0+1]-left)
            # Upper parabola by interpolation with |A''_z| <= 2.
            pivot = F(k,10)
            d = min(hi-pivot, F(1,10), max(lo-pivot, 0, (slope+F(1,10))/2))
            best.append(left+d*(slope+F(1,10)-d))
        chords.append(max(best))
    for sign in (-1, 1):
        for kind, ceilings in [('speed', cones), ('interpolation', chords)]:
            scores = []
            for i, (v, ceiling) in enumerate(zip(vectors, ceilings)):
                up = F(-sign*v[2]-1, SCALE)
                diff = max(0, up-ceiling)
                d = 0
                if diff > 0:
                    # Lower bound to distance from unit-length proxy to cap.
                    r2 = (25-ceiling**2)*(25-up**2)
                    r = F(1+isqrt(int(r2*SCALE**2)), SCALE)
                    d = F(isqrt(max(0, int((50-2*(ceiling*up+r))*SCALE**2))), SCALE)
                scores.append((d, diff, i))
            d, delta, i = max(scores)
            print(kind, sign, 'marks', sum(y>0 for _,y,_ in scores), 'vertical', float(max(y for _,y,_ in scores)),
                  'sphere', float(d), 'line', marks[i][0][1] if d else '-')


def baseline(data, marks, vectors):
    direct = json.loads((PARENT/'direct.json').read_text())
    x, za, zb = np.asarray(direct['controls_um']).T*1e-6
    knots = direct['step']
    origin = min((b+100*q*k)//knots for (k,_), (b,q) in zip(data.pressure, sample.CLOCK))
    field = BSpline(np.arange(-3,len(x)+1), np.stack([x,za,zb], axis=1), 3, extrapolate=False)
    a = [m[0] for m,_ in marks]
    b = [sample.B+sample.Q*n[0] for _,n in marks]
    ha, za, _ = field([float(t/knots-origin) for t in a]).T
    hb, _, zb = field([float(t/knots-origin) for t in b]).T
    target = np.array([float(5+F(3,2)*(y-x)) for x,y in zip(a,b)])
    fixed = np.abs(np.hypot(ha+hb-5,zb-za)-target)
    print('world +x', f'{np.max(fixed):.9f}', np.count_nonzero(fixed <= 1.6))
    yaws = np.deg2rad(np.arange(3600)/10)
    u,v,w = np.array(vectors,float).T / SCALE
    px = np.outer(np.cos(yaws), u)-np.outer(np.sin(yaws), v)
    py = np.outer(np.sin(yaws), u)+np.outer(np.cos(yaws), v)
    for sign in (-1,1):
        residual = np.abs(np.sqrt((ha+hb-px)**2+py**2+(zb-za-sign*w)**2)-target)
        print('yaw', sign, f'{np.min(residual.max(axis=1)):.9f}', np.max(np.sum(residual<=1.605, axis=1)))


def main(root):
    data, positive = sample.selected(root)
    marks = sorted((a,b) for a,b in data.marks if a[1] in positive)
    raw = loadmat(Path(root)/'sw15_090aprh10.mat', variable_names=['head','pitch'], squeeze_me=True)
    for shift in (0, -1, 1):
        print('shift', shift)
        vectors = directions(raw, marks, shift)
        triples(marks, vectors)
        pressure(data, marks, vectors)
        if not shift:
            baseline(data, marks, vectors)


if __name__ == '__main__':
    main(sys.argv[1])
