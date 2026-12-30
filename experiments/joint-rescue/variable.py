"""A varying number of loud arrivals. No supplied source counts or times."""
import numpy as np
from scipy.ndimage import maximum_filter1d
from steer import _waves
from echo_free import _paths
import echo_free
import steer
import trim


def extra(x, tau):
    z = _waves(x, tau)
    energy = np.sum(abs(z)**2, axis=2)
    rms = .5*np.sqrt(np.median(energy.reshape(len(x), 4, 64, 16).mean(3), axis=2))
    scale = np.maximum(1.e-6, rms[:, :, None])
    power = energy/scale**2
    height = np.sqrt(power.max(axis=1))
    peaks = height * (height == maximum_filter1d(height, 41, axis=1))
    # Count and remove peaks only when they rise clearly above the floor.
    top = np.sort(np.partition(peaks, -12, axis=1)[:, -12:], axis=1)
    features = list(top.T)
    f = .5*abs(z.sum(2))/scale
    other = np.sqrt(np.maximum(0., power-f**2))
    for cutoff in (4.8, 6.0, np.inf):
        remove = maximum_filter1d(peaks, 13, axis=1) > cutoff
        for a in (np.sqrt(power), f-.45*other):
            p = np.maximum(a*(~remove[:, None, :]), 0.)
            local = p*(p == maximum_filter1d(p, 41, axis=2))
            vals = np.sort(np.partition(local, -4, axis=2)[:, :, -4:], axis=2)
            features.extend([vals[:, :, k].max(1) for k in range(4)])
            features.append(vals.mean(2).max(1))
            b = p[:, :, 32:944].reshape(len(x), 4, -1, 4).max(3)
            for lo, hi in [(30, 34), (23, 51)]:
                features.extend(_paths(b, lo, hi).T)
    return np.column_stack(features)


def search(x, tau):
    return np.column_stack((steer.extra(x, tau), echo_free.extra(x, tau),
                            trim.extra(x, tau), extra(x, tau)))
