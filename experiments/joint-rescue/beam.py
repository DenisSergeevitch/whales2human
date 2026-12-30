"""Separate detection path. Only waveform and pre-specified look direction are inputs."""
import numpy as np
from scipy.fft import rfft, irfft, ifft
from scipy.ndimage import maximum_filter1d


N = 4096
FFT = 4224
FR = np.arange(FFT // 2 + 1, dtype=float) * 16000 / FFT
F = np.where((FR >= 1600) & (FR <= 5500))[0]
W = (2 * np.pi * FR[F] / 16000).astype('f')
PASS = np.minimum(np.minimum((FR[F] - 1600) / 800, (5500 - FR[F]) / 800), 1).astype('f')


def layout(x, tau):
    if x.shape[1:] != (4, N) or tau.shape != (len(x), 4):
        raise ValueError('Shape error')
    f = rfft(x, n=FFT, axis=2, workers=1)
    w = np.exp(1j * tau[:, :, None].astype('f') * W)
    wanted = (f[:, :, F] * w).sum(axis=1) / 2.0
    opposite = (f[:, :, F] * w.conj()).sum(axis=1) / 2.0
    # Projection onto the orthogonal complement of the opposite plane wave.
    cross = (w * w).mean(axis=1)
    scale = np.sqrt(np.maximum(1.0 - np.abs(cross) ** 2, 0.16))
    diff = (wanted - cross * opposite) / scale
    reverse = (opposite - cross.conj() * wanted) / scale

    def env(a):
        buf = np.zeros((len(a), FFT), dtype=np.complex64)
        buf[:, F] = a * PASS
        z = np.abs(ifft(buf, axis=1, workers=1))[:, :N]
        s = z.reshape(len(x), 64, 64)
        rms = np.sqrt(np.median(np.mean(s * s, axis=2), axis=1))[:, None]
        return z / np.maximum(rms, 1e-08)

    def map_legacy():
        # Geometric control. Convert geometric delays of target to legacy
        # [0,1,2,3], leaving opposite wave misaligned as it would be in a beam.
        omega = 2 * np.pi * np.arange(FFT // 2 + 1) / FFT
        z = f * np.exp(1j * (tau - np.arange(4))[:, :, None] * omega).astype('complex64')
        return irfft(z, n=FFT, axis=2, workers=1)[:, :, :N]
    return ((env(wanted), env(opposite), env(diff), env(reverse)), map_legacy())


def detector(x, tau, control=True):
    (a, b, g, h), aligned = layout(x, tau)
    # Peaks separated by more than 100 samples. No pulse spacing template.

    def pooled(z):
        good = z * (maximum_filter1d(z, 201, axis=1) == z)
        v = np.partition(good, -6, axis=1)[:, -6:]
        v = np.sort(v, axis=1)[:, ::-1]
        return np.column_stack((v[:, 0], v[:, 3], v[:, 4], v[:, :4].mean(1), v[:, 1:4].mean(1)))
    ap, bp, gp, hp = map(pooled, (a, b, g, h))
    out = [ap, bp, gp, hp, ap - bp, gp - hp]
    for left, right in [(a, b), (g, h)]:
        other = maximum_filter1d(right, 9, axis=1)
        out.append(pooled(left - 0.65 * other))
        out.append(pooled(left ** 2 / (1.0 + other)))
    return (np.column_stack(out), aligned)


# Specialist M: local features around five observed energy peaks.
fr = np.arange(2049) * 16000 / 4096.0
band = np.clip(np.minimum(fr - 1600, 5400 - fr) / 750, 0, 1).astype('f')


def local(x, tau):
    z = ifft(rfft(x, axis=2) * band, n=4096, axis=2)
    power = np.linalg.norm(z, axis=1)
    scale = np.sqrt(np.median((power ** 2).reshape(len(x), 64, 64).mean(axis=-1), axis=1))
    z /= np.maximum(scale[:, None, None], 1e-08)
    peaks = power * (power == maximum_filter1d(power, 355, axis=1))
    centers = np.argsort(-peaks, axis=1)[:, :5]
    offsets = np.arange(-125, 126)
    ii = (centers[:, :, None] + offsets).clip(0, 4095)
    waves = z[np.arange(len(x))[:, None, None], :, ii]
    anchor = waves[:, :, 125, :]
    alen = np.maximum(np.linalg.norm(anchor, axis=2), 1e-08)
    steering = anchor / alen[:, :, None]
    inst = np.angle(np.sum(waves[:, :, 122:129, :] * np.conj(waves[:, :, 121:128, :]), axis=(2, 3))).clip(0.95, 1.8)
    rot = np.exp(1j * inst[:, :, None] * tau[:, None, :])
    norm = np.linalg.norm(waves, axis=3)

    def energy(vector):
        return np.abs(np.einsum('bjtc,bjc->bjt', waves, vector.conj()))
    co = energy(steering)
    relative = energy(steering * np.conj(rot) ** 2)
    forward = energy(rot.conj() / 2)
    backward = energy(rot / 2)
    residual = np.sqrt(np.maximum(0, norm ** 2 - co ** 2))
    beam = relative - 0.5 * co
    out = []

    def pool(a):
        s = np.sort(a, axis=1)
        out.extend([s[:, -1], s[:, -2], s[:, -3], s[:, -4], s[:, -4:].mean(1), s.mean(1)])
    pool(alen)
    pool(inst)
    pool(forward[:, :, 125])
    pool(backward[:, :, 125])
    for q in (norm, co, relative, forward, backward, residual, beam, forward - 0.5 * backward):
        pool(q[:, :, np.abs(offsets) >= 10].max(-1))
        pool(q[:, :, np.abs(offsets) <= 11].max(-1))
    for q in (relative, forward, residual, beam):
        pool(np.maximum(q[:, :, np.abs(offsets) >= 10] - 1.5, 0).sum(axis=2))
    return np.column_stack(out)
