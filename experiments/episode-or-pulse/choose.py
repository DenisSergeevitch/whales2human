"""One independent three-by-three pulse assignment from a four-channel array."""

import sys
from itertools import permutations
from pathlib import Path

import numpy as np
from scipy.signal import firwin

PERMS = np.array(list(permutations(range(3))))
HEADER = ["row"] + ["p" + "".join(map(str, p)) for p in PERMS]
I = np.array([0, 0, 1])
J = np.array([1, 2, 2])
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
    """Fixed transient window and one scalar normalization per packet."""
    if not np.isfinite(row).all():
        return None
    raw = row - row[:, :, :1, :]
    # The taper excludes both ends, so only centred, fully supported samples matter.
    z = np.zeros_like(raw, dtype=np.float64)
    z[:, :, 16:-16, :] = np.lib.stride_tricks.sliding_window_view(raw, 33, axis=2) @ BAND
    z *= WINDOW[None, None, :, None]
    energy = np.sum(z * z, axis=(2, 3), keepdims=True)
    if not (energy > 0).all() or not np.isfinite(energy).all():
        return None
    return z / np.sqrt(energy)


def correlations(z):
    """Return R for each permutation, then edges 01, 02, 12, then lag."""
    ft = np.fft.rfft(z, n=NFFT, axis=2)
    gram = np.einsum("sifc,sjfc->sijf", ft.conj(), ft)
    idx = np.arange(3)
    power = gram[:, idx, idx].real
    # E[i,p] = sum over all 16 channel pairs of ||X_i * Y_p||^2.
    energy = ((power[0] * WEIGHTS) @ power[1].T) / NFFT
    if not (energy > 0).all() or not np.isfinite(energy).all():
        return None
    p, q = PERMS[:, I], PERMS[:, J]
    # conj(X_i * Y_q) times (X_j * Y_p), summed over the 16 channel pairs.
    cross = gram[0, I, J] * gram[1, q, p]
    cross[..., -1] *= 0.5  # Split the old Nyquist bin into positive and negative.
    corr = np.fft.irfft(cross, n=NFFT * UPSAMPLE, axis=-1)[..., LAGS] * UPSAMPLE
    return corr / np.sqrt(energy[I, q] * energy[J, p])[..., None]


def maximum(r):
    """Exact finite maximum. A strict upper bound can discard a suffix of u."""
    n = r.shape[-1]
    h = n // 2
    best = -np.inf
    for s1, s2 in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        a, b, c = s1 * r[0], s2 * r[1], (s1 * s2) * r[2]
        b_top, c_top = b.max(), c.max()
        for i in np.argsort(a)[::-1]:
            if a[i] + b_top + c_top <= best:
                break
            # For a fixed u = i-h, both v and v-u must be on the grid.
            lo, hi = max(0, i - h), min(n, i + h + 1)
            feasible = a[i] + b[lo:hi] + c[lo - i + h : hi - i + h]
            best = max(best, feasible.max())
    return float(best / 3)


def scores(row):
    z = packets(row)
    r = None if z is None else correlations(z)
    if r is None:
        return np.zeros(6)
    return np.array([maximum(edges) for edges in r])


def run(path, out):
    data = np.load(path, allow_pickle=False, mmap_mode="r")
    if data.shape[1:] != (2, 3, 256, 4) or data.dtype.kind != "f" or data.dtype.itemsize != 8:
        raise ValueError("Expected float64 with shape (N, 2, 3, 256, 4)")
    print(*HEADER, sep="\t", file=out)
    for i, row in enumerate(data):
        print(i, *(f"{v:.12f}" for v in scores(row)), sep="\t", file=out)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python -IB choose.py BLIND.npy >submission.tsv")
    run(Path(sys.argv[1]), sys.stdout)
