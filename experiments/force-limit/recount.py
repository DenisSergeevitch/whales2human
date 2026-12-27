"""Different numerical checks. Shares the input reader and lists, no fit code."""
from pathlib import Path
import sys

import numpy as np
from scipy.interpolate import BSpline
from scipy.optimize import brentq
from scipy.spatial import ConvexHull
from scipy.spatial.distance import pdist, cdist

from inputs import TARGET, SKIP, FAULT, TAGS, tag_data, track_data, windows

HERE = Path(__file__).parent
C = np.cos(np.pi/18)
N_SOFT = (2/9.81 + (1-C)/2 + .01)*2/(1+C)
R = (1-C+.02)/(1+C)
J_SOFT = N_SOFT + np.sqrt(2-2*np.sqrt(1-R*R))


def polar(a, m):
    q, z = [np.linalg.norm(v, axis=1) for v in (a, m)]
    theta = np.arccos(np.clip((a*m).sum(axis=1)/(q*z), -1, 1))
    return q, theta, z


def joint(vertices, cap):
    # At cap<1, points inside the original convex hull give redundant disks.
    # Because radii = cap * norm, no distinct disk contains another.
    # A nonempty intersection then includes a pair of touching boundaries.
    r = cap*np.linalg.norm(vertices, axis=1)
    if np.all(np.linalg.norm(vertices-vertices.mean(axis=0), axis=1) <= r):
        return False
    i, j = np.triu_indices(len(r), 1)
    diff = vertices[j]-vertices[i]
    dist = np.linalg.norm(diff, axis=1)
    if np.any(dist > r[i]+r[j]):
        return True
    along = (r[i]**2-r[j]**2+dist**2)/(2*dist)
    unit = diff/dist[:, None]
    base = vertices[i]+along[:, None]*unit
    offset = np.sqrt(np.maximum(0, r[i]**2-along**2))[:, None]*unit[:, ::-1]*[-1, 1]
    candidates = np.vstack([base+offset, base-offset])
    return not np.any(np.all(cdist(candidates, vertices) <= r+1e-11, axis=1))


def flags(a, m):
    q, angle, z = polar(a, m)
    points = q[:, None]*np.column_stack((np.cos(angle), np.sin(angle)))
    hull = points[ConvexHull(points).vertices]
    n = (9.81-2)*q.max() > (9.81+2)*q.min()
    d = np.ptp(angle) > 2*np.arcsin(2/9.81)
    j = joint(hull, 2/9.81)
    n_soft = (1-N_SOFT)*q.max() > (1+N_SOFT)*q.min()
    j_soft = joint(hull, J_SOFT)
    m_fail = (C-.01)*z.max() > 1.01*z.min()
    return np.array([n, d, j, j and not (n or d), n_soft, j_soft, m_fail,
                     j_soft and not m_fail], dtype=int)


def fixed(key, side, q, angle, world):
    # Independent spline evaluator, chord angles, scalar bisection for the gain.
    offset = [0., 1449.8284635437687]
    rate = [1., 205450067768625183022964074073/205451257437561618233232245370]
    times = [np.arange(i, j+1)*s/10+b for t, b, s in zip(TARGET, offset, rate)
             for i, j in [TARGET[t][key]]]
    points = np.array(world['controls_tenth_um'][side])/1e7
    step = world['step_ms']/1000
    start = np.floor(min(t[0] for t in times)/step)
    spline = BSpline((np.arange(len(points)+4)-3+start)*step, points, 3)
    f = spline.derivative(2)(times[side]) - [0, 0, 9.81]
    v = np.linalg.norm(f, axis=1)
    err = brentq(lambda e: max((v-e)/q)-min((v+e)/q), 0, 20)
    delta = 2*np.arcsin(pdist(f/v[:, None])/2)
    angular = np.degrees(np.max(pdist(angle[:, None])-delta))/2
    return err, angular


def primary(tag, a, m, tracks):
    entries = (HERE/'primary.txt').read_text().split('window ')[1:]
    for block in entries:
        (key, name, *_), *rows = [line.split() for line in block.splitlines()]
        if name != tag:
            continue
        i, j = TARGET[tag][key]
        q, angle, z = polar(a[i:j+1], m[i:j+1])
        for row in rows:
            if row[0] == 'track':
                err, deg = fixed(key, int(tag.endswith('b')), q, angle, track_data(tracks, row[1]))
                assert abs(err-float(row[3])) < 1e-6 and abs(deg-float(row[8])) < 1e-6
            if row[0] == 'field_ratio_min_eta_reject':
                assert abs(z.max()/z.min()-float(row[1])) < 1e-8


def main(data, tracks):
    rows = [line.split() for line in (HERE/'controls.txt').read_text().splitlines()]
    expected = {r[0]: list(map(int, r[7:])) for r in rows if r[0] in TAGS}
    attach = windows()
    totals = np.zeros(8, dtype=int)
    examples = {}
    for tag in TAGS:
        a, m, p = tag_data(data, tag)
        if tag in TARGET:
            primary(tag, a, m, tracks)
        x = np.arange(len(p))
        lo, hi = attach[tag]
        mask = (x >= lo) & (x < hi) & np.isfinite(p)
        for v in (a, m):
            mask &= np.isfinite(v).all(axis=1) & (np.linalg.norm(v, axis=1)>0)
        for i, j in TARGET.get(tag, {}).values():
            mask &= (x < i-300) | (x > j+300)
        if tag in SKIP:
            mask &= abs(x-SKIP[tag]) > 300
        for i, j in FAULT.get(tag, []):
            mask &= (x < i-10) | (x > j+10)
        starts = 1200*np.where(mask[:len(p)//1200*1200].reshape(-1, 1200).all(axis=1))[0]
        counts = np.zeros(8, dtype=int)
        strata = np.zeros(3, dtype=int)
        for first in starts:
            s = slice(first, first+1200)
            strata[0 if max(p[s]) <= 25 else 1 if min(p[s]) >= 100 else 2] += 1
            f = flags(a[s], m[s])
            if f[3]:
                examples.setdefault('joint_only', (tag, first))
            if f[7]:
                examples.setdefault('filtered_field_pass', (tag, first))
            counts += f
        assert [len(starts), *strata, *counts] == expected[tag], tag
        totals += counts
    print('fixed_track_diagnostics_ok', 6)
    print('control_tags', len(TAGS), 'blocks', sum(row[0] for row in expected.values()))
    print('counts', *totals)
    for k, v in examples.items():
        print('first_example', k, *v)


if __name__ == '__main__':
    main(*sys.argv[1:])
