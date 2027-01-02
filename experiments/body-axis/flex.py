"""Per-mark spherical caps around one globally rotated posture proxy."""
from pathlib import Path
import runpy
import sys

import numpy as np


def screen(root, helper):
    axis = runpy.run_path(str(helper))
    r, target, head, pitch, _ = axis['load'](root)
    length = np.linalg.norm(r, axis=1)
    assert np.all(length > 0)
    phase = head + np.deg2rad(np.arange(3600)[:,None] / 10)
    horizontal = (r[:,0]*np.cos(phase) + r[:,1]*np.sin(phase))*np.cos(pitch)

    def distance(angle):
        return np.sqrt(length**2 + 25 - 10*length*np.cos(angle))

    print('sign half_angle_deg best_max_m max_inside pass_all')
    for sign in (-1, 1):
        dot = horizontal + sign*r[:,2]*np.sin(pitch)
        beta = np.arccos(np.clip(dot/length, -1, 1))
        previous = np.inf
        for degrees in (0, 10, 20, 30, 45, 60, 90):
            alpha = np.deg2rad(degrees)
            low = distance(np.maximum(0, beta-alpha))
            high = distance(np.minimum(np.pi, beta+alpha))
            error = np.maximum(0, np.maximum(low-target, target-high))
            if degrees == 0:
                baseline = axis['errors'](r, target, head, pitch, sign)
                np.testing.assert_allclose(error, baseline, atol=1e-12, rtol=0)
            assert np.all(error <= previous + 1e-12)
            previous = error
            best = error.max(axis=1).min()
            hits = (error <= 1.605).sum(axis=1).max()
            print(sign, degrees, f'{best:.6f}', hits, int(hits == len(target)))


if __name__ == '__main__':
    helper = Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).with_name('axis.py')
    screen(Path(sys.argv[1]), helper)
