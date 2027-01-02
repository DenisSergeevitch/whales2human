"""Blind three-to-six extension of the signed pulse convolution rule."""

import sys
from itertools import permutations

import numpy as np
from scipy.signal import firwin

CHOICES = np.array(list(permutations(range(6), 3)))
HEADER = ["row"] + ["p" + "".join(map(str, p)) for p in CHOICES]
I, J = np.array([0, 0, 1]), np.array([1, 2, 2])
P, Q = np.array(list(permutations(range(6), 2))).T
# A directed pair (p,q) has index 5p+q minus the skipped diagonal, if passed.
A, B = CHOICES[:, I], CHOICES[:, J]
INDEX = 5 * A + B - (B > A)
NFFT = 1024
UPSAMPLE = 4
LAGS = np.arange(-64 * UPSAMPLE, 64 * UPSAMPLE + 1)
BAND = firwin(33, [1800, 7200], pass_zero=False, fs=16000, window="hann")
ABS_T = abs(np.arange(-96, 160))
WINDOW = 0.5 + 0.5 * np.cos(np.pi * np.clip(ABS_T - 32, 0, 48) / 48)
WINDOW[ABS_T >= 80] = 0
WEIGHTS = np.full(NFFT // 2 + 1, 2.0)
WEIGHTS[[0, -1]] = 1.0


def packets(row):
    """Mark each unusable packet individually. Only its own choices are lost."""
    z = np.zeros_like(row, dtype=np.float64)
    with np.errstate(over="ignore", invalid="ignore"):
        raw = row - row[:, :1, :]
        z[:, 16:-16, :] = np.lib.stride_tricks.sliding_window_view(raw, 33, axis=1) @ BAND
        z *= WINDOW[None, :, None]
        energy = np.sum(z * z, axis=(1, 2))
    valid = np.isfinite(row).all(axis=(1, 2)) & np.isfinite(energy) & (energy > 0)
    z[~valid] = 0.0
    z[valid] /= np.sqrt(energy[valid])[:, None, None]
    return z, valid


def correlations(z):
    """Three X edges times 30 ordered Y edges. No other question enters."""
    ft = np.fft.rfft(z, n=NFFT, axis=1)
    x, y = [np.einsum("ifc,jfc->ijf", f.conj(), f) for f in (ft[:3], ft[3:])]
    px = x[np.arange(3), np.arange(3)].real
    py = y[np.arange(6), np.arange(6)].real
    # Retain the original three-column norm reduction.
    energy = np.column_stack(
        [((px * WEIGHTS) @ g.T) / NFFT for g in (py[:3], py[3:])]
    )
    good = ((energy > 0) & np.isfinite(energy)).all(axis=0)
    energy[:, ~good] = 1.0
    # Inner product of the 16 convolution pairs X_i * Y_q and X_j * Y_p.
    cross = x[I, J][:, None, :] * y[Q, P][None, :, :]
    cross[..., -1] *= 0.5
    corr = np.fft.irfft(cross, n=NFFT * UPSAMPLE, axis=-1)[..., LAGS] * UPSAMPLE
    scale = np.sqrt(energy[I[:, None], Q] * energy[J[:, None], P])
    return np.ascontiguousarray(corr / scale[..., None]), good


def maximum(a0, b0, c0):
    """Exact legacy objective with a bound on the remaining lags."""
    n = len(a0)
    h = n // 2
    best = -np.inf
    order = np.argsort(a0)
    for s1, s2 in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        a, b, c = s1 * a0, s2 * b0, (s1 * s2) * c0
        b_top, c_top = b.max(), c.max()
        for i in (order[::-1] if s1 > 0 else order):
            if a[i] + b_top + c_top <= best:
                break
            lo, hi = max(0, i - h), min(n, i + h + 1)
            feasible = a[i] + b[lo:hi] + c[lo - i + h : hi - i + h]
            best = max(best, feasible.max())
    return float(best / 3)


def scores(row):
    result = np.zeros(len(CHOICES))
    z, valid = packets(row)
    if not valid[:3].all() or valid[3:].sum() < 3:
        return result
    corr, good = correlations(z)
    usable = (valid[3:] & good)[CHOICES].all(axis=1)
    for k in np.flatnonzero(usable):
        a, b, c = INDEX[k]
        result[k] = maximum(corr[0, a], corr[1, b], corr[2, c])
    return result


def run(path, out):
    data = np.load(path, allow_pickle=False, mmap_mode="r")
    if data.shape[1:] != (9, 256, 4) or data.dtype != np.dtype("<f8"):
        raise ValueError("Expected little-endian float64 with shape (N, 9, 256, 4)")
    print(*HEADER, sep="\t", file=out)
    for i, row in enumerate(data):
        print(i, *(f"{v:.12f}" for v in scores(row)), sep="\t", file=out)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python -IB pool_reader.py masked.npy >submission.tsv")
    run(sys.argv[1], sys.stdout)
