"""Waveform coherence and competing past candidates. No samples after frame z+2."""

import numpy as np
from scipy import fft


def competitors(q, e, x, y, z):
    # Forbid significant interior peaks duplicated at an endpoint or y.
    v = 10 * np.log10(np.maximum(1, e))

    def closest(before):
        start, end = (x - 500, x - 25) if before else (x + 11, z - 11)
        idx = q.searchsorted(start)
        count = q.searchsorted(end, side="right") - idx
        pos = np.arange(max(1, count.max()))
        a = q[np.minimum(len(q) - 1, idx[:, None] + pos)]
        eligible = pos < count[:, None]
        if not before:
            eligible &= abs(a - y[:, None]) > 10
        dif = np.where(eligible, abs(v[a] - v[x, None]), np.inf)
        best = np.argmin(dif, axis=1)
        good = eligible.any(axis=1)
        best_pair = np.arange(len(x)), best
        return np.where(good, a[best_pair], x), np.where(good, dif[best_pair], 200.0)

    return np.column_stack((*closest(True), *closest(False)))


def coherence(pcm, k, q, e, tri):
    n = len(tri)
    if not n:
        return np.empty((0, 7))
    c = np.vstack([competitors(q, e, *tri[i : i + 2048].T) for i in range(0, n, 2048)])
    t, index = np.unique(np.column_stack((tri, c[:, 0], c[:, 2])).astype(int), return_inverse=True)
    loc = t[:, None] * k + k // 2 + np.arange(-2 * k - 1, 2 * k)
    wave = np.diff(pcm[loc].astype(float), axis=1)
    wave -= wave.mean(1, keepdims=True)
    wave /= np.maximum(1e-12, np.linalg.norm(wave, axis=1))[:, None]
    spectrum = fft.rfft(wave, n=5 * k)
    x, y, z, p, h = index.reshape(-1, 5).T
    a, b = np.concatenate((x, x, y, x, x)), np.concatenate((y, z, z, p, h))
    code, rev = np.unique(np.minimum(a, b) * len(t) + np.maximum(a, b), return_inverse=True)
    out = np.empty(len(code))
    for j in range(0, len(code), 2048):
        u, v = np.divmod(code[j : j + 2048], len(t))
        corr = fft.irfft(spectrum[u] * spectrum[v].conj(), n=5 * k)
        out[j : j + 2048] = abs(corr[:, np.arange(-k, k + 1)]).max(axis=1)
        if j == 0:
            # A direct full convolution, independent of FFT and padding.
            dense = abs(np.correlate(wave[u[0]], wave[v[0]], "full"))
            assert abs(out[0] - max(dense[3 * k - 1 : 5 * k])) < 1e-9
    xy, xz, yz, xp, xh = out[rev].reshape(5, n)
    xp[c[:, 1] == 200] = 0
    xh[c[:, 3] == 200] = 0
    return np.column_stack((xy, xz, yz, xp, c[:, 1], xh, c[:, 3]))
