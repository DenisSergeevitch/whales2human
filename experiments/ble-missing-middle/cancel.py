"""T-3326. Can we subtract either contribution and predict the other on disjoint channel pairs?"""

import numpy as np
from scipy.signal.windows import tukey

BAND = slice(16, 61)
F = np.fft.rfftfreq(128, 1 / 16000)[BAND]
WEIGHTS = tukey(128, alpha=0.5)[:, None]
I, J, K, L = np.array([[0, 1, 2, 3], [0, 2, 1, 3], [0, 3, 1, 2]]).T


def spectra(clip):
    if clip.shape != (128, 4):
        raise ValueError("need a complete clip on four channels")
    return np.fft.rfft(clip * WEIGHTS, axis=0)[BAND]


def response(delay, flanks):
    """Estimate the relative response of four channels at each frequency, without the centre."""
    h = np.exp(-2j * np.pi * F[:, None] * delay)
    aligned = np.stack([spectra(clip) * h.conj() for clip in flanks])
    outer = aligned[:, :, :, None] * aligned[:, :, None, :].conj()
    # Pool up to five consecutive bins per flank, then give flanks equal weight.
    cov = np.stack([outer[:, max(0, i - 2) : i + 3].sum(axis=1) for i in range(len(F))])
    cov /= np.trace(cov, axis1=2, axis2=3)[:, :, None, None] + 1e-30
    _, vec = np.linalg.eigh(cov.mean(axis=1))
    return 2 * h * vec[:, :, -1]


def agreement(y, a, b):
    """Cancel a on each pair. The two estimates of b should agree up to known factors."""

    def cross(x, i, j):
        return x[:, i] * a[:, j] - x[:, j] * a[:, i]

    left = cross(y, I, J) * cross(b, K, L)
    right = cross(y, K, L) * cross(b, I, J)
    total = np.sum(abs(left) ** 2 + abs(right) ** 2)
    if total == 0:
        return None
    return 2 * np.vdot(right, left).real / total


def decide(y, a, b):
    # Identical templates make both denominators zero in exact arithmetic.
    if np.array_equal(a, b):
        return -1
    scores = (agreement(y, a, b), agreement(y, b, a))
    if None in scores:
        return -1
    return int(min(scores) > 0.5)
