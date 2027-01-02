"""Necessary conditions for a single bottom return. Distances in m, times in s."""
from itertools import combinations
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import observations as obs

L, C, U = 43., 1450., 10.
TILTS = np.array([0, 15, 30, 45, 60, 80])
RANGES = np.array([5000., 10000., 20000.])


def contrast(x):
    return x[:3, None]-x[None, 3:]


def failures(mask):
    return int(mask.sum()), int(mask[0, 2]), int(mask[2, 0])


def report(i, j, t, e, allow, data):
    lo, hi, grid = data
    # Plane under the array vs. a point anywhere on the bottom.
    h = grid[3]-allow-hi[1]
    b = max(0., hi[1]-lo[0])
    k = min(21000., grid[24]-allow-hi.max())
    assert min(h, k) > 0 and np.ptp(t, axis=1).max()+2*e < .1
    gap = t[j]-t[i]
    assert gap.min() > 2*e
    lower = (C-U)*(gap-2*e)
    upper = (C+U)*(gap+2*e)
    # Minimum difference between front and rear direct + image sums.
    delay = contrast(t[i])+contrast(t[j])-4*e
    motion = U*(gap[:3, None]+gap[None, 3:]+4*e)
    valid = C*delay-motion > 0
    q = np.where(valid, lower[:3, None]/upper[None, 3:], -np.inf)
    caps = 1+(b+L*np.tan(np.radians(TILTS)))/h
    angles = np.degrees(np.arctan(np.maximum(0., (q-1)*h-b)/L))
    plane = [failures(q > cap) for cap in caps]
    root = np.sqrt(lower[:3, None])-np.sqrt(upper[None, 3:])
    limit = L/np.sqrt(2*k)
    point = failures(root > limit)
    strongest = max(0., root.max())
    kmax = L**2/(2*strongest**2) if strongest else np.inf

    # Height above the bounce depth, conditional on phone-5 direct range.
    p5 = (1600+U)*(gap[5]+2*e)
    assert max(RANGES)+p5/2 <= 21000
    altitude = p5*(2*RANGES+p5)/(4*k)
    # Post-score check using the same direct range caps.
    a = max(0., k-p5/2-L)
    limits = limit*np.sqrt(1-a/(RANGES+L))
    if strongest >= limit:
        dmin = np.inf
    else:
        dmin = max(0., a/(1-(strongest/limit)**2)-L)
    short = [int((root > z).sum()) for z in limits]

    print('pair', i+1, j+1, 'e_ms', e*1000, 'allow', allow,
          'min sum advantage', round((C*delay-motion).min(), 5))
    print('  ratio', round(q.max(), 8), 'angle', round(angles.max(), 4),
          'plane', [n[0] for n in plane], 'horizontal long', plane[0][1:])
    print('  root', round(root.max(), 7), 'Kmax', round(kmax, 2),
          'point', point, 'at range', short, 'range floor', round(dmin, 2))
    print('  height caps', altitude.round(3))
    if allow == 500 and e == .00025:
        print('  H, B, K', h, b, k, 'plane caps', caps.round(7))
        print('  ratio floor matrix', q.round(8), 'minimum tilt', angles.round(4))
        print('  root difference matrix', root.round(6), 'limit', round(limit, 6))
        print('  p5 cap', round(p5, 6), 'conditional limits', limits.round(6))


def run(folder):
    folder.mkdir(parents=True, exist_ok=True)
    data = obs.depths(folder)
    t = obs.timings(folder)
    print('front rows 0,1,2 vs rear columns 3,4,5. Long comparisons 0–5, 2–3.')
    print('plane tilts', TILTS, 'conditional ranges', RANGES)
    for error_ms in (.25, 0, .15, .5, 1, 2):
        for allowance in (500, 0, 1000, 2000):
            for i, j in combinations(range(3), 2):
                report(i, j, t, error_ms/1000, allowance, data)


if __name__ == '__main__':
    run(Path(sys.argv[1]).resolve())
