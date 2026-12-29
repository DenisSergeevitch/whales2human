"""Second numerical checks of the stereo assignment test. Assertions must stay enabled."""
from collections import Counter
from decimal import Decimal as D
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import minimize_scalar

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recordings
import score
import drift


def radius(x, y):
    """Solve using a generic complex eigensolver and scalar bounded minimization."""
    a, b = [v/np.sqrt(np.vdot(v, v).real) for v in (x, y)]
    gram = [v[:, :, None]*v[:, None, :].conj() for v in (a, b)]
    def objective(t):
        values = np.linalg.eigvalsh(t*gram[0]+(1-t)*gram[1])
        return -values[:, 0].sum()
    sol = minimize_scalar(objective, bounds=(0, 1), method='bounded', options={'xatol':1e-14})
    if not sol.success:
        raise ArithmeticError('Scalar minimization failed')
    return np.sqrt(max(0., -sol.fun))


def synthetic():
    a, b = np.eye(2, dtype=complex)
    examples = [(a[None], (13j*a)[None], 0.),
                (a[None], (4*b)[None], np.sqrt(.5)),
                (np.array([a, 0*b]), np.array([0*a, b]), 0.),
                (a[None], np.array([[1., 1j]]), np.sin(np.pi/8))]
    for x, y, target in examples:
        assert abs(radius(x, y)-target) < 1e-7
        assert abs(score.distance(score.normalized(x), score.normalized(y))-target) < 1e-7
    rng = np.random.default_rng(179)
    for _ in range(50):
        x, y = rng.normal(size=(2, 33, 2)) + 1j*rng.normal(size=(2, 33, 2))
        u, v = score.normalized(x), score.normalized(y)
        assert abs(radius(x, y)-score.distance(u, v)) < 1e-7
    print('analytic cases and 50 complex comparisons passed')


def direct(w):
    # Evaluate the transform directly. No use of FFT or the computed radius.
    phase = np.outer(np.arange(3, 36), np.arange(120))
    hann = np.sin(np.pi*np.arange(120)/119)**2
    return np.exp(-2j*np.pi*phase/120) @ (w*hann[:, None])


def pulses(item, mapped, rows, points):
    a = rows[item.lines[0]]
    times = sorted(t for i in item.lines for t in rows[i].times[:2])
    if len(times) == 4:
        assert item.answers[0] == (a.times[1] > rows[item.lines[1]].times[1])
    raw = mapped[a.line]
    expected, frames = [], []
    for t, w in zip(times, item.cuts):
        c = round((t-a.start)*120000)+60000
        assert sum(abs(v-t) <= D('.003') for v in points) == 1
        slab = raw[c-360:c+361]
        integers = 721*slab.astype(np.int64)-slab.sum(axis=0)
        peak = int(np.argmax(abs(integers).sum(axis=1)[120:-120])) + 120
        cut = integers[peak-60:peak+60]/721
        assert np.allclose(w, cut, rtol=0, atol=1e-8)
        f = direct(cut)
        assert np.allclose(f, score.spectrum(w), rtol=1e-10, atol=1e-7)
        expected.append(f)
        frames.append(slab.tobytes())
    return expected, frames


def corrected(x, y, delay, gain):
    f = np.arange(3, 36)*1000
    mult = 10**(gain/80)*np.exp(1j*.5*np.pi*f*delay/10**6)
    u = np.column_stack((x[:, 0]/mult, x[:, 1]*mult))
    v = np.column_stack((y[:, 0]*mult, y[:, 1]/mult))
    return radius(u, v)


def compare_drift(x, y):
    """Cross-check a maximum, a minimum and one interior grid point by direct solves."""
    all_values = drift.levels(x, y)
    errors = []
    for i in (int(np.argmin(all_values)), int(np.argmax(all_values)), 73):
        delay, gain = drift.GRID[i]
        errors.append(abs(corrected(x, y, delay, gain)-all_values[i]))
    return max(errors)


def main():
    synthetic()
    if len(sys.argv) == 1:
        return
    args = recordings.arguments()
    keep, refs, allowed = recordings.assemble(args)
    limits = score.thresholds(refs, allowed)
    rows, mapped = recordings.read(args)
    points = [t for row in rows for t in row.times]
    index = {x.line: x for x in rows}
    ratings, segments = [], []
    for ref in refs:
        uv, frames = pulses(ref, mapped, index, points)
        ratings.append(radius(*uv))
        segments.append(frames)
    for group, ids in allowed.items():
        n = len(ids)
        if limits[group] is not None:
            compare = sorted(ratings[i] for i in ids)[(9*n-1)//10]
            assert abs(compare-limits[group]) < 1e-7
    decisions = Counter()
    held_segments = []
    for item in keep:
        raw, frames = pulses(item, mapped, index, points)
        assert not any(key in chunk for key in item.keys for chunk in held_segments)
        held_segments.extend(frames)
        for k in allowed[item.group]:
            assert refs[k].group != item.group
            assert not any(key in chunk for key in item.keys for chunk in segments[k])
            assert not any(key in chunk for key in refs[k].keys for chunk in frames)
        static = score.scores(np.array(raw))
        a, b, p, q = raw
        costs = [max(radius(a, p), radius(b, q)), max(radius(a, q), radius(b, p))]
        assert max(abs(static['stereo']-costs)) < 1e-7
        key = item.answers[0]
        if limits[item.group] is not None:
            good = [i for i in (0, 1) if costs[i] < limits[item.group]]
            assert min(abs(v-limits[item.group]) for v in costs) > score.EPS
            label = (('listed' if key in good else 'reversed') if len(good) == 1 else
                     ('both' if good else 'neither'))
            decisions[label] += 1
        for x in (a, b):
            for y in (p, q):
                assert compare_drift(x, y) < 1e-7
    print('integer center reconstruction and direct Fourier sums agree for',
          2*len(refs)+4*len(keep), 'pulses')
    print('no shared peak signatures inside held-out and reference cuts')
    print('second eigensolver confirms', 2*len(keep), 'assignment costs and',
          12*len(keep), 'gain and lag checks within 1e-7')
    print('classification', *(f'{name}={decisions[name]}' for name in sorted(decisions)))


if __name__ == '__main__':
    main()
