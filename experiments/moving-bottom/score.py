"""Moving-source and seabed hypotheses on the T-3412 derived table."""
from collections import Counter
import csv
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from math import hypot, sqrt
from pathlib import Path
from statistics import mean
import sys

EXPECTED = 'c9de617e962a17c4b174c9cfe163bdad75b2c933015898aa141038c65cc31c46'
C = 1500.
M = C/1000
EPS = 1e-6


@dataclass(frozen=True)
class Track:
    line: int
    ocean: str
    dep: str
    week: str
    day: str
    file: str
    n: int
    H: float
    h: float
    sec: float
    med: float
    drift: float
    direct: float
    echo: float
    direct_first: bool


def panel(path):
    if sha256(path.read_bytes()).hexdigest() != EXPECTED:
        raise ValueError('Expected the 561-row T-3412 table pinned in plan.md')
    cases = []
    counts = Counter()
    with path.open(newline='') as file:
        for line, r in enumerate(csv.DictReader(file,delimiter='\t'),2):
            o = r['ocean']
            counts[o, 'raw'] += 1
            offers = []
            for d,e in [('d1','e2'), ('d2','e1')]:
                if all(r[k+suffix] for k in (d,e) for suffix in ('_q','_ipi_ms')):
                    offers.append((min(Decimal(r[d+'_q']),Decimal(r[e+'_q'])), d, e))
            if not offers:
                continue
            quality, d, e = max(offers, key=lambda a: a[0])
            if quality < 2:
                continue
            counts[o, 'clear'] += 1
            a, b = Decimal(r[d+'_ipi_ms']), Decimal(r[e+'_ipi_ms'])
            if abs(a-b) > Decimal('.15'):
                continue
            counts[o, 'match'] += 1
            cases.append(Track(line, o, r['deployment'], r['iso_week'], r['date_utc'],
                               r['file_sha256'], int(r['n_pairs']), float(r['z_h_m']),
                               float(r['h_bot_m']), float(r['dur_s']), float(r['dt_med_ms']),
                               float(r['dt_drift_ms']), float(a), float(b), d == 'd1'))
    assert [(counts[o,'match'], counts[o,'clear']) for o in ('Atlantic','Pacific')] == [(129,154),(43,50)]
    return cases, counts


def slope(d, radius):
    return d/sqrt(4*radius**2-d*d)


def axis(d, radius, r):
    return hypot(d/2, r*slope(d,radius))


def limits(t, V, tol, padding):
    """Return metres needed by each relaxation, metres allowed, and verdicts."""
    a, b = M*(t.direct-tol), M*(t.echo+tol)
    s0, s1 = M*(t.med-1), M*max(0.,t.med-t.drift-1)
    if not (0 <= a < 2*t.h and 0 <= b < 2*t.h and 0 <= s1 <= s0 < 2*t.H):
        return None
    A, B = slope(a,t.h), slope(b,t.h)
    P, Q = slope(s0,t.H), slope(s1,t.H)
    U = t.H+t.h
    u, v = hypot(1,A), hypot(1,B)
    factor = max(0., B-P)/(A+P)
    distance = V*(t.sec+padding)/(1-V/C)
    lower = (U-b/2-factor*U)/(v+u*factor)
    radial = (U-b/2)/(B-Q)-U/(A+Q) if B>Q else float('inf')
    base = (lower-distance)*(v+u*factor) > EPS
    both = base or radial-distance > EPS
    static = lower*(v+u*factor) > EPS or radial > EPS
    return max(0,lower), max(0,radial), distance, base, both, static


def endpoint(t, surface, direct):
    if not 0 < surface < 2*t.H:
        return None
    lag = M*(t.direct if direct else t.echo)
    if not 0 < lag < 2*t.h:
        return None
    # Largest r allowed by z <= H.
    hi = sqrt(t.H**2-(surface/2)**2)/slope(surface,t.H)
    lo = 0.
    def mismatch(r):
        z = axis(surface,t.H,r)
        return axis(lag,t.h,r) + (z if direct else -z) - t.H-t.h
    if mismatch(lo)>0 or mismatch(hi)<0:
        return None
    for _ in range(80):
        mid = (lo+hi)/2
        if mismatch(mid)<0:
            lo = mid
        else:
            hi = mid
    r = (lo+hi)/2
    z = axis(surface,t.H,r)
    if not 0 <= z <= t.H:
        return None
    D, E = hypot(r,t.H-z), hypot(r,t.H+z)
    bottom = hypot(r,t.H+2*t.h+(-z if direct else z))
    assert abs(E-D-surface) <= M*EPS
    assert abs(bottom-(D if direct else E)-lag) <= M*EPS
    return r,z,D


def witness(t, sign):
    first, last = (M*(t.med+k*sign*t.drift/2) for k in (-1,1))
    a = endpoint(t,first,t.direct_first)
    b = endpoint(t,last,not t.direct_first)
    if a is None or b is None:
        return None
    r, s = max(a[0],b[0]), max(first,last)
    if axis(s,t.H,r) > t.H:
        return None
    n, k = t.n, t.n//4+1
    travel = (t.sec-(b[2]-a[2])/C)*(n-2*k+1)/(n-1)
    if travel <= 0 or k < 3:
        return None
    dr, ds = abs(b[0]-a[0]), abs(first-last)
    dz = ds/2 + slope(s,t.H)*dr + r*ds*4*t.H**2/(4*t.H**2-s*s)**1.5
    return hypot(dr,dz)/travel, sign, a[0], a[1], b[0], b[1]


def groups(tracks, flags, field):
    result = []
    for key in sorted({getattr(t,field) for t in tracks}):
        sub = [t for t in tracks if getattr(t,field) != key]
        if sub:
            result.append(mean(flags[t] for t in sub))
    return ('%.5f..%.5f'%(min(result),max(result)) if result else 'unsupported')


def summarize(cases, V, tol, padding, show):
    checks = {t:limits(t,V,tol,padding) for t in cases}
    cert = {t:min((z for s in (1,-1) if (z:=witness(t,s)) is not None and z[0] <= V-EPS),
                  default=None) for t in cases}
    print('speed',V,'spacing error',tol,'duration pad',padding)
    for o in ('Atlantic','Pacific'):
        tracks = [t for t in cases if t.ocean == o]
        weeks = sorted({t.week for t in tracks})
        print(o, 'tracks',len(tracks),'skips',sum(checks[t] is None for t in tracks),
              'files dates weeks deployments',*(len({getattr(t,k) for t in tracks})
                                                for k in ('file','day','week','dep')))
        for name,index in [('zero',5), ('median',3), ('range',4), ('witness',None)]:
            flag = {t:bool(checks[t] and checks[t][index]) if index else cert[t] is not None
                    for t in tracks}
            avg = mean(mean(flag[t] for t in tracks if t.week == w) for w in weeks)
            print(' ',name,sum(flag.values()),'equal_week',f'{avg:.5f}',
                  'drop_week',groups(tracks,flag,'week'),'drop_deployment',groups(tracks,flag,'dep'))
        print(' weekly week n median range witnesses')
        for week in weeks:
            group = [t for t in tracks if t.week == week]
            print(' ',week,len(group),*(sum(bool(checks[t] and checks[t][i]) for t in group)
                                       for i in [3,4]),sum(cert[t] is not None for t in group))
        for cls,i in [('median',3), ('range',4)]:
            ids = [t.line for t in tracks if checks[t] and checks[t][i]]
            print(' ',cls,'excluded lines',*ids)
    print('witness line speed_bound sign r_start z_start r_end z_end (relative metres)')
    for t in cases:
        if cert[t]:
            assert checks[t] and not checks[t][4]
            print(' ',t.line,*(f'{x:.6f}' for x in cert[t]))
    if show:
        print('details line orientation lag_D lag_E minimum_m radial_m allowed_m')
        for t in cases:
            if checks[t]:
                print(' ',t.line, 'D1-E2' if t.direct_first else 'E1-D2',t.direct,t.echo,
                      *(f'{x:.6f}' for x in checks[t][:3]))


if __name__ == '__main__':
    rows, stats = panel(Path(sys.argv[1]))
    print('counts',sorted(stats.items()))
    for setting in [(10,.25,.01), (20,.5,2.01)]:
        summarize(rows,*setting,'--details' in sys.argv[2:])
