"""Numerical cross-check, not a continuous certificate. No optimizer imports."""
from pathlib import Path
import json
import sys

import numpy as np
from scipy.interpolate import BSpline
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent/'attached-source'
sys.path.insert(0, str(PARENT))
import sample


def length(x):
    return np.linalg.norm(x, axis=-1)


def inner(x, y):
    return np.sum(x*y, axis=-1, keepdims=True)


def radius(v):
    return 5*v/length(v)[:,None]


def check(root, path):
    data, credit = sample.selected(root)
    mat = loadmat(Path(root)/'sw15_090aprh10.mat', variable_names=['head','pitch'], squeeze_me=True)
    plan = json.loads(Path(path).read_text())
    sign, shift, step = plan['sign'], plan['shift'], plan['step']
    controls = np.asarray(plan['um'], dtype=float).reshape((-1,3,3))*1e-6
    t0 = min(((b+100*q*k)//step)*step for (b,q),(k,_) in zip(sample.CLOCK,data.pressure))
    end = (len(controls)-3)*step/1000
    knots = np.arange(-3,len(controls)+1)*step/1000
    curve = BSpline(knots, controls, 3, extrapolate=False)
    print('sign', sign, 'shift', shift, 'interval_s', end)
    # Recover S' and S'' from V = r u with |u|=1. Radial acceleration
    # of u is -|u'|^2 u, and perpendicular part follows by projection.
    peaks = []
    for start in range(0,len(controls)-3,16):
        grid = np.linspace(start*step/1000, min(start+16,len(controls)-3)*step/1000,
                           min(16,len(controls)-3-start)*1024+1)
        (a,b,v), (a1,b1,v1), (a2,b2,v2) = [curve(grid, nu=order).transpose(1,0,2)
                                          for order in range(3)]
        r = length(v)[:,None]
        u = v/r
        r1 = inner(v1,u)
        u1 = (v1-r1*u)/r
        u2 = (v2-inner(v2,u)*u-2*r1*u1)/r-inner(u1,u1)*u
        peaks.append([min(a[:,2]), min(b[:,2]), min((a+5*u)[:,2]), min(length(a-b)), np.min(r),
                      max(length(a-b)), max(length(a1)), max(length(b1)), max(length(a1+5*u1)),
                      max(length(a2)), max(length(b2)), max(length(a2+5*u2))])
    extrema = [fun(x) for fun,x in zip([min]*5+[max]*7,zip(*peaks))]
    print('depth A B S, min AB V, max AB, max speed A B S, max accel A B S')
    print(*(f'{x:.9f}' for x in extrema))
    assert (min(extrema[:5]) > 0 and extrema[3] >= 4 and extrema[5] <= 20
            and max(extrema[6:9]) <= 5 and max(extrema[9:]) <= 2)
    errors = []
    for side, ((b,q),(k,z)) in enumerate(zip(sample.CLOCK,data.pressure)):
        t = np.array([float((b+100*q*i-t0)/1000) for i in range(k,k+len(z))])
        errors.append(max(abs(curve(t)[:,side,2]-np.array(z,float)/1000)))
    print('pressure A B', *(f'{x:.9f}' for x in errors))
    assert max(errors) <= 1
    credited = sorted((a,b) for a,b in data.marks if a[1] in credit)
    other = [(a,b) for a,b in data.marks if a[1] not in credit]
    assert len(credited) == 70 and len(other) == 156

    def times(rows):
        return np.array([[float((a[0]-t0)/1000),float((sample.B+sample.Q*b[0]-t0)/1000)]
                         for a,b in rows]).T

    # For a credited mark apply opposite local shifts. Solve first arrival
    # relation by fixed point, then adjust the shift by bisection.
    speed = 1500
    q = float(sample.Q)
    half = .000499
    ta,tb = times(credited)

    def resid(dt):
        ra, rb = ta-dt, tb+q*dt
        a = curve(ra)[:,0]
        b = curve(rb)[:,1]
        e = ra-5/speed
        for _ in range(10):
            f = curve(e)
            s = f[:,0]+radius(f[:,2])
            new = ra-length(s-a)/speed
            e, old = new, e
        assert max(abs(e-old)) < 1e-12
        return (rb-e)*speed-length(s-b), e, s

    ll = np.full(len(credited),-half)
    rr = -ll
    left = resid(ll)[0]
    right = resid(rr)[0]
    print('endpoint margins m', f'{min(-left):.9f}', f'{min(right):.9f}')
    for _ in range(45):
        mid = (ll+rr)/2
        pos = resid(mid)[0] >= 0
        rr[pos] = mid[pos]
        ll[~pos] = mid[~pos]
    error, e, source = resid(mid)
    assert min(-left) > 0 and min(right)>0 and max(abs(error)) < 1e-8
    index = [round(a[0]/100)+shift for a,_ in credited]
    angle = mat['head'][index]
    pitch = mat['pitch'][index]
    dx = np.cos(pitch)*np.exp(1j*angle)
    truth = 5*np.array([dx.real, dx.imag, sign*np.sin(pitch)]).T
    discrepancy = length((source-curve(e)[:,0])-truth)
    bracket = np.array([ta-.0005-5/1495,ta+.0005-5/1505])
    bound = max(max(length(radius(curve(t)[:,2])-truth)) for t in bracket)
    print('credited max local error ms', f'{1000*max(abs(mid)):.9f}', 'max discrepancy m',
          f'{max(discrepancy):.9f}', 'rank', int(np.argmax(discrepancy))+1,
          'emission bracket endpoints m', f'{bound:.9f}')

    assert max(discrepancy) < .5
    # Select an underwater source on the segment between the
    # two arrival positions for each uncredited pair.
    ta,tb = times(other)
    dt = np.clip((ta-tb)/(1+q),-half,half)
    ra, rb = ta-dt, tb+q*dt
    a,b = curve(ra)[:,0],curve(rb)[:,1]
    dist = length(a-b)
    da = (dist-speed*(rb-ra))/2
    u = ra-da/speed
    s = a+(da/dist)[:,None]*(b-a)
    slack = min(dist-speed*abs(rb-ra))
    assert slack>0 and min(s[:,2])>=0
    for position, arrival in ((a,ra),(b,rb)):
        assert max(abs(speed*(arrival-u)-length(position-s)))<1e-8
    times_all = np.sort(np.r_[e,u])
    print('other slack m', f'{slack:.9f}', 'min emission gap ms',
          f'{1000*min(np.diff(times_all)):.9f}')
    assert (0<times_all[0]<times_all[-1]<end and min(np.diff(times_all))>0
            and np.isfinite(extrema).all())


if __name__ == '__main__':
    assert len(sys.argv) >= 3
    for item in sys.argv[2:]:
        check(sys.argv[1],item)
