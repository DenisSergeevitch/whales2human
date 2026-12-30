"""Reconstruct all six synthetic interventions. No fitting or test scores."""
from pathlib import Path
import sys
import numpy as np
from scipy.signal import lfilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import freefield
from instrument import synth

ARMS = ("free", "linked", "side", "silent", "same", "double")
ARRAY = .385 * np.array([[1,1,1], [1,-1,-1], [-1,1,-1], [-1,-1,1]]) / np.sqrt(8)
N = 4096
TOL = 1.e-5


def difference(pair):
    return pair[1].astype(float) - pair[0]


def old_control():
    """The old angle edit moves the optional negative replacement too."""
    total = np.zeros((2, 3), int)
    for tag in "NV":
        for i in range(30000, 30128):
            x, tau, meta = synth(tag, 8, i)
            alt = meta[0]
            hole = (x == 0).all(axis=1)
            where = np.flatnonzero(hole[0])
            assert np.array_equal(*hole) and len(where) == 61 and np.ptp(where) == 60
            total[alt, 0] += 1
            for j, kw in enumerate((dict(mutate=45),
                                    dict(rival_offsets=[60,-60,60,-60,60])), 1):
                y, u, info = synth(tag, 8, i, **kw)
                assert np.array_equal(meta, info) and np.array_equal(tau, u)
                assert np.array_equal(hole, (y == 0).all(axis=1))
                changed = np.max(abs(difference(x)-difference(y))) > 1.e-4
                assert changed == bool(j == 1 and alt)
                total[alt, j] += changed
    for alt, counts in enumerate(total):
        print("old alt", alt, "n angle-change timing-change", *counts)


def standard(v):
    return v / np.sqrt(np.sum(v*v, axis=-1, keepdims=True))


def recipe(g, wide):
    """Regenerate the timing law and chirp parameters from primitive draws."""
    spacing = g.integers(*( (391,789) if wide else (502,523) ), size=4)
    start = g.integers(160, 3696 - sum(spacing))
    positions = np.cumsum([start, *spacing])
    freq = g.uniform(*( (2450,4550) if wide else (2750,4060) ))
    return positions, (freq, g.uniform(2.5,4.7), g.uniform(-.016,.016))


def audit(tag, i):
    def rng(k):
        return np.random.default_rng([156384 if tag == 'N' else 529183, 782931, i, k])

    # Same primitive noise draws. No calls to the candidate timing, shape,
    # direction or pulse functions. Build source and rival fields separately.
    wide = tag == 'V'
    g = rng(0)
    u = standard(g.standard_normal(3))
    v = standard(np.cross(u, g.standard_normal(3)))
    angle = g.uniform(-.22,.22) if wide else g.uniform(-.08,.08)
    slopes = angle + np.arange(-2,3) * g.uniform(-.09,.09)
    directions = standard(u + slopes[:,None]*v)
    level = 1.75*g.uniform(.85,1.15)
    noise = g.standard_normal((4,N), dtype=np.float32)
    a = g.uniform(.06,.5)
    background = level*lfilter([np.sqrt(1-a*a)], [1., -a], noise, axis=1).astype('f')
    background += g.uniform(.05,.35)*np.sin(g.uniform(.15,1.9)*np.arange(N)
                                             + g.uniform(-np.pi,np.pi,(4,1)))
    gain = g.uniform(.78,1.22,4)
    for _ in range(16):
        sensor, t = g.integers(4), g.integers(N)
        background[sensor,t] += g.uniform(-13,13)
    if wide:
        background += g.uniform(.1,.3)*g.standard_normal((1,N))
    drift = g.uniform(-1,1,4)*(2.2 if wide else 1.5)
    clock, form = recipe(g,wide)
    alt = g.random() < .4
    replace = standard(rng(1).standard_normal(3))
    amp = .62*(g.uniform(3.4,5.) if i%2 else g.uniform(1.7,2.7))
    lost, echo, refl = g.integers(5), g.integers(70,278), g.random()<.5
    draws = g.random((5,2))
    power, phase = amp*(.85+.30*draws[:,0]), 1.6*draws[:,1]-.8

    def add(field, time, direction, shape, strength, offset):
        """Vectorized construction in double precision for all five positions."""
        f, width, chirp = shape
        delays = (np.broadcast_to(direction,(5,3)) @ ARRAY.T)*(16000/1500)
        delays += time[:,None]*drift/N
        dx = np.arange(-22,23) - delays[:,:,None]
        envelope = np.exp(-.5 * (dx / width / np.where(dx>0,1.15,.84))**2)
        carrier = np.cos((np.pi*f/8000 + chirp*dx)*dx + offset[:,None,None])
        waves = envelope*carrier*strength[:,None,None]*gain[None,:,None]
        assert time.min()>=22 and time.max()<N-22 and np.diff(time).min()>44
        field[:,time[:,None]+np.arange(-22,23)] += waves.transpose(1,0,2)

    base = np.broadcast_to(background,(2,4,N)).astype(float)
    power[lost] = 0
    add(base[1], clock, directions, form, power, phase)
    if alt:
        add(base[0], clock, replace, form, power, phase)
    mirror = np.array([1.,1.,-1.])
    if refl:
        add(base[1], clock+echo, directions*mirror, form, -.72*power, phase)
        if alt:
            add(base[0], clock+echo, replace*mirror, form, -.72*power, phase)

    # Reuse the same rival amplitudes and phases across all interventions.
    rivals = []
    for key in [10,11]:
        b = rng(key)
        bearing = standard(b.standard_normal(3))
        times, shape = recipe(b, True)
        z = b.random((5,2))
        rivals.append((bearing, times, shape, 3.3+2*z[:,0], 2*z[:,1]-1))

    err = residual = 0.
    silent = freefield.draw(tag,i,"silent")[0]
    for t in [clock[lost]] + ([clock[lost]+echo] if refl else []):
        assert np.all(silent[:,:,t-22:t+23] == background[:,t-22:t+23])

    for arm in ARMS:
        waves, tau, info = freefield.draw(tag,i,arm,diagnostics=True)
        a0, r0, t0, f0, j0, specs, reflected, cmd = info
        assert (a0,j0,reflected)==(alt,lost,refl)
        assert np.array_equal(clock,t0) and tuple(f0)==form
        assert np.max(abs(cmd-u))<1.e-12 and np.max(abs(r0-replace))<1.e-12
        assert np.max(abs(tau-(ARRAY@u)*16000/1500))<1.e-12
        assert waves.shape==(2,4,N) and waves.dtype==np.float32
        assert np.isfinite(waves).all() and not (waves==0).all(axis=1).any()
        assert len(specs)==1+int(arm=="double")
        common = np.zeros((4,N))
        for k, (bearing, times, shape, strength, offsets) in enumerate(rivals[:len(specs)]):
            if arm=='linked':
                times = clock + rng(12).integers(-78,79) + rng(13).integers(-7,8)*np.arange(5)
            if arm=='side':
                bearing = (u+v)/np.sqrt(2)
            if arm=='same':
                shape = form
            rd, rt, rf = specs[k]
            assert np.max(abs(bearing-rd))<1.e-12
            assert np.array_equal(times,rt) and shape==tuple(rf)
            if arm!='silent':
                add(common,times,bearing,shape,strength,offsets)
        assert np.array_equal(waves[:,common==0],silent[:,common==0])
        err = max(err, np.max(abs(waves-(base+common))))
        residual = max(residual, np.max(abs(difference(waves)-difference(silent))))
        assert err < TOL and residual < TOL, (tag,i,arm,err,residual)
    near = np.cos(np.pi/12)
    return int(alt), int(refl), int(alt and replace@u>=near), int(rivals[0][0]@u>=near)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError("Enable assertions")
    assert set(freefield.ARMS)==set(ARMS)
    old_control()
    for tag in "NV":
        stats = np.array([audit(tag,i) for i in range(1001)])
        print(tag, "n alt echo replacement-near rival-near",len(stats),*stats.sum(0))
    print("PASS 12012 pairs, including replacements. Absolute tolerance", TOL)
