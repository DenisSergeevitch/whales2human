"""Search for additional coherent peaks after dropping neighborhoods of loud events."""
import numpy as np
from scipy.ndimage import maximum_filter1d
from steer import _waves
from echo_free import _paths


def extra(x, tau):
    z = _waves(x, tau)
    energy = np.sum(abs(z)**2, axis=2)
    rms = .5*np.sqrt(np.median(energy.reshape(len(x), 4, 64, 16).mean(3), axis=2))
    scale = np.maximum(1.e-6, rms[:, :, None])
    power = energy/scale**2
    height = power.max(1)
    peaks = height * (height == maximum_filter1d(height, 65, axis=1))
    top = np.argsort(-peaks, axis=1)[:, :5]
    clearance = abs(top[:, :, None]-np.arange(1024)).min(1) > 6
    f = .5*abs(z.sum(2))/scale
    other = np.sqrt(np.maximum(0., power-f**2))
    features = []
    for a in (np.sqrt(power), f, f-.45*other):
        p = np.maximum(a*clearance[:, None, :], 0.)
        local = p*(p == maximum_filter1d(p, 41, axis=2))
        vals = np.sort(np.partition(local, -4, axis=2)[:, :, -4:], axis=2)
        features.extend([vals[:, :, k].max(1) for k in range(4)])
        features.append(vals.mean(2).max(1))
        b = p[:, :, 32:944].reshape(len(x), 4, -1, 4).max(3)
        for lo, hi in [(30, 34), (23, 51)]:
            features.extend(_paths(b, lo, hi).T)
    return np.column_stack(features)
