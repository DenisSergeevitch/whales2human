"""Four prespecified windows. Print the numerical certificates and sensitivities."""
from fractions import Fraction as F
import sys

import numpy as np
from scipy.optimize import brentq

from inputs import TARGET, TRACKS, tag_data, track_data, valid
from limits import G, CAP, budget, field, floors, lengths, project, reject, solve

CLOCK = ((F(0), F(1)), (
    F(29786908090383526662348837183541179206057099, 20545125743756161823323224537000000000),
    F(205450067768625183022964074073, 205451257437561618233232245370)))
BUDGETS = [(0, 0), (10, 0), (0, .01), (10, .01), (20, .02), (30, .05)]


def average(v, size):
    return v[:(len(v)//size)*size].reshape(-1, size, 3).mean(axis=1)


def sensitivities(a, m, i, u, n, cert):
    # Removing a second touching no support point cannot lower its certificate.
    seconds = (i+np.arange(len(a)))//10
    affected = np.unique(seconds[list(cert.indices)])
    removed = [(solve(u[seconds != s]).upper, s) for s in affected]
    val, which = min(removed)
    print('omit_second_min', f'{val:.9f}', 'at', which, 'of', len(np.unique(seconds)),
          'seconds', 'supports_in', len(affected))
    shifts = [solve(project(a[1:-1], m[1+j:len(a)-1+j])).upper for j in (-1, 0, 1)]
    means = [solve(project(average(a, k), average(m, k))).upper for k in (5, 10)]
    print('lag_-1_0_1_and_means_5_10', *(f'{v:.9f}' for v in shifts+means))
    print('norm/joint_flags', *(f'{reject(n, norm)}{reject(cert.upper, joint)}'
                                for norm, joint in (budget(*b) for b in BUDGETS)))
    ratio, eta, fail = field(m)
    print('field_ratio_min_eta_reject', f'{ratio:.9f}', f'{eta:.9f}', fail)
    # Equivalent acceleration floors, plus an illustrative larger error after field.md.
    s = (1+np.cos(np.radians(10)))/2
    for eta in (.01, .025):
        bn, bj = budget(10, eta)
        print('filtered_floors_N_J_m/s2', eta, *(f'{max(0., G*(CAP+s*v)):.7f}'
                                               for v in (n-bn, cert.lower-bj)))
    if cert.upper > CAP:
        b = brentq(lambda beta: budget(beta, 0)[1]-cert.upper, 0, 90)
        e = brentq(lambda eta: budget(0, eta)[1]-cert.upper, 0, .9)
        print('joint_thresholds_deg_eta', f'{b:.7f}', f'{e:.8f}')
    else:
        print('no_joint_rejection_even_at_zero')


def fixed(a, u, w, key, side):
    first = [windows[key][0] for windows in TARGET.values()]
    step = w['step_ms']
    start = min((b+q*100*i)//step for i, (b, q) in zip(first, CLOCK))
    points = np.asarray(w['controls_tenth_um'][side], dtype=float)
    knots = np.diff(points, n=2, axis=0) * (1e-7/(step*.001)**2)
    b, q = CLOCK[side]
    location = [divmod(b+q*100*i, step) for i in range(first[side], first[side]+len(a))]
    j = np.array([k-start for k, _ in location])
    r = np.array([float(x/step) for _, x in location])[:, None]
    assert 0 <= min(j) and max(j)+1 < len(knots)
    accel = (1-r)*knots[j]+r*knots[j+1]
    assert lengths(accel).max() <= 2
    force = accel - [0, 0, G]
    f, z = lengths(force), lengths(a)
    # Intersect all intervals (f_i +/- error)/z_i.
    d = np.maximum(0., (f[:, None]*z-z[:, None]*f)/(z[:, None]+z))
    x, y = np.unravel_index(np.argmax(d), d.shape)
    theta = np.arctan2(u[:, 1], u[:, 0])
    direction = force/f[:, None]
    angle = np.arccos(np.clip(direction @ direction.T, -1., 1.))
    error = np.maximum(0., np.abs(theta[:, None]-theta)-angle)/2
    v, w = np.unravel_index(np.argmax(error), error.shape)
    print('norm_error_m/s2', f'{d[x,y]:.8f}', 'rows', x, y,
          'angle_error_floor_deg', f'{np.degrees(error[v,w]):.8f}', 'rows', v, w)


def main(data, tracks):
    for beta, eta in BUDGETS:
        print('allowance', beta, eta, *(f'{v:.9f}' for v in budget(beta, eta)))
    for side, (tag, windows) in enumerate(TARGET.items()):
        aa, mm, p = tag_data(data, tag)
        for key, (i, j) in windows.items():
            a, m = aa[i:j+1], mm[i:j+1]
            assert valid(a, m, p[i:j+1]) and len(a) == j-i+1
            u = project(a, m)
            n, d, c = floors(u)
            print('window', key, tag, 'samples', len(a))
            print('N_D_J', *(f'{v:.12f}' for v in (n, d, c.upper)))
            print('center', *(f'{v:.15f}' for v in c.center))
            print('absolute_indices', *(i+k for k in c.indices))
            print('weights', *(f'{v:.15f}' for v in c.weights))
            sensitivities(a, m, i, u, n, c)
            for name in TRACKS:
                if name.startswith(key):
                    print('track', name, end=' ')
                    fixed(a, u, track_data(tracks, name), key, side)


if __name__ == '__main__':
    main(*sys.argv[1:])
