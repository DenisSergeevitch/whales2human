"""Three independent signal-processing paths for the artificial 16 kHz task."""
import numpy as np
from scipy.fft import rfft
from scipy.ndimage import correlate1d, maximum_filter1d
from scipy.signal import lfilter


_WINDOW = np.hanning(32).astype(np.float32)
_T = np.arange(-12, 13, dtype=np.float64)
_PHASE = 2 * np.pi * 3400 / 16000 * _T
_ENV = np.exp(-0.5 * (_T / 3.5) ** 2)
_COS, _SIN = [v / np.linalg.norm(v) for v in (_ENV * np.cos(_PHASE), _ENV * np.sin(_PHASE))]


def spectrum(x):
    """F. Local power at 2.5–4.5 kHz in overlapping tapered frames."""
    # 255 frames on each of channels 1 and 3. No peak or phase estimates.
    frames = np.lib.stride_tricks.sliding_window_view(x[:, 1::2], 32, axis=-1)[..., ::16, :]
    z = rfft(frames * _WINDOW, axis=-1, workers=1)[..., 5:10]
    power = (z.real ** 2 + z.imag ** 2).sum(axis=-1)
    power /= np.maximum(power.mean(axis=-1, keepdims=True), 1e-12)
    # Pool channels noncoherently. Append one dummy frame to tile 16 blocks.
    pooled = np.pad(power.mean(axis=1), ((0, 0), (0, 1)))
    blocks = pooled.reshape(len(x), 16, 16).max(axis=-1)
    return np.log1p(np.partition(blocks, -4, axis=1)[:, -4:]).mean(axis=1)


def waveform(x):
    """W. Phase-insensitive normalized template responses, channels 0 and 2."""
    u = x[:, ::2]
    strength = correlate1d(u, _COS, mode='constant') ** 2
    strength += correlate1d(u, _SIN, mode='constant') ** 2
    strength /= np.maximum(strength.mean(axis=-1, keepdims=True), 1e-12)
    # Keep one response per 128-sample block. Use the fourth largest on each
    # channel, so one overwhelming transient alone cannot decide the score.
    blocks = strength.reshape(len(x), 2, 32, 128).max(axis=-1)
    fourth = np.partition(blocks, -4, axis=-1)[..., -4]
    return np.sqrt(fourth).mean(axis=-1)


def rhythm(x):
    """T. Broadband RMS envelope comb, no templates or spectral filtering."""
    power = np.einsum('bct,bct->bt', x, x).reshape(len(x), 512, 8).sum(axis=-1)
    power /= np.maximum(power.mean(axis=-1, keepdims=True), 1e-12)
    amp = np.sqrt(power)
    np.minimum(amp, 2.0, out=amp)
    # Smoothed[j] peaks across frames j-1, j, j+1, in units of eight samples.
    smooth = np.maximum(amp[:, :-2], amp[:, 1:-1])
    np.maximum(smooth, amp[:, 2:], out=smooth)
    best = np.zeros(len(x), dtype=amp.dtype)
    for period in (63, 64, 65):
        # Onset frame 77..181 inclusive. Discard the weakest of five slots.
        seq = [smooth[:, 76 + j * period:181 + j * period] for j in range(5)]
        score = sum(seq, np.zeros_like(seq[0], dtype=np.float64)) - np.minimum.reduce(seq)
        np.maximum(best, score.max(axis=1), out=best)
    return best / 4.0


def _basic(x):
    """One raw presence score per window per method, columns F, W, T."""
    if x.ndim != 3 or x.shape[1:] != (4, 4096):
        raise ValueError('Expected (batch, 4, 4096)')
    if len(x) == 0:
        return np.empty((0, 3), dtype=np.float64)
    return np.column_stack((spectrum(x), waveform(x), rhythm(x))).astype(np.float64)


MODES = 'clean weak loud echo rival loss motion clocks mix'.split()
LABELS = list('AFWST')


def scene(domain, m, i):
    test = True
    assert domain in ('T', 'J', 'K')
    transfer = domain == 'K'
    constrained = False
    rng = np.random.default_rng([11291226 if domain == 'T' else 90016428, ord(domain), m, i])
    r = rng.uniform
    n = 4096
    sd = r(0.85, 1.15) * (1.8 if m in (2, 8) else 1)
    noise = rng.standard_normal((4, n), dtype=np.float32)
    if test:
        a = r(0.12, 0.45)
        noise = lfilter([np.sqrt(1 - a * a)], [1.0, -a], noise, axis=1).astype('f')
        noise += r(0.06, 0.27) * np.sin(r(0.1, 0.45) * np.arange(n) + r(-3, 3, (4, 1)))
    x = noise * sd
    t0 = rng.integers(620, 1451)
    times = t0 + np.r_[0, np.cumsum(rng.integers(506, 519, 4))]
    if transfer:
        # Causal narrow noise superimposed on the original background.
        x += r(0.05, 0.21) * np.sin(r(0.23, 1.9) * np.arange(n) + r(-np.pi, np.pi, (4, 1)))
        times = t0 + np.r_[0, np.cumsum(rng.integers(503, 522, 4))]
    u = np.arange(-18, 19)

    def pulse(y, time, level, lag, freq, phase, width, pol=1):
        for k in range(4):
            offset = int(np.rint(lag[k]))
            t = u + offset - lag[k]
            if transfer:
                w = width * np.where(t <= 0, 0.84, 1.15)
                v = np.exp(-0.5 * (t / w) ** 2) * np.cos(2 * np.pi * freq * t / 16000 + phase - 0.007 * t * t)
            else:
                v = np.exp(-0.5 * (t / width) ** 2) * np.cos(2 * np.pi * freq * t / 16000 + phase + 0.012 * t * t)
            y[k, time + offset + u] += pol * level * gain[k] * v
    gain = r(0.78, 1.22, 4)
    freq = r(2750, 3980) if transfer else r(2950, 3820)
    width = r(2.6, 4.4) if test else r(3.2, 3.8)
    base = r(0.91, 1.09) if constrained else r(0.65, 1.35)
    lag = np.arange(4) * base
    drift = r(-1, 1, 4) * (1.0 if constrained else 4.5) if m in (7, 8) else np.zeros(4)
    slope = r(-1, 1) * (0.12 if constrained else 0.42) if m in (6, 8) else 0
    if m in (2, 8):
        for _ in range(16):
            k = rng.integers(4)
            x[k, rng.integers(550, 4000)] += r(-13, 13)
    if m in (4, 8):
        dt = rng.integers(-64, 65)
        drift_other = rng.integers(-6, 7) if transfer else 3
        for j, t in enumerate(times):
            pulse(x, t + dt + j * drift_other, r(3.3, 5.3), -lag + drift * t / n, freq, r(-1, 1), width)
    y = x.copy()
    weak = i % 2 == 0
    amp = (r(1.7, 2.7) if weak else r(3.4, 5.0)) * (0.62 if m in (1, 8) else 1)
    loss = int(rng.integers(5)) if m in (5, 8) else -1
    echo = rng.integers(62, 280)
    reflected = m == 3 or (m == 8 and (not transfer or rng.random() < 0.5))
    for j, t in enumerate(times):
        shift = lag + drift * t / n + slope * (j - 2) * np.arange(4)
        phase = r(-0.8, 0.8)
        level = amp * r(0.85, 1.15)
        pulse(y, t, level, shift, freq, phase, width)
        if reflected:
            pulse(y, t + echo, 0.78 * level, -lag + drift * t / n, freq, phase, width, -1)
    if loss >= 0:
        t = times[loss] + (int(rng.integers(-5, 6)) if transfer else 0)
        y[:, t - 30:t + 31] = 0
        x[:, t - 30:t + 31] = 0
    return (np.stack((x, y)), rng.random(2))


def predict(x):
    # A: three high absolute amplitudes in separated frames on a single sensor.
    p = np.abs(x[:, 0])
    amp = np.partition(p.reshape(len(x), 32, 128).max(2), -3, axis=1)[:, -3]
    amp = amp / np.maximum(np.mean(p[:, :512], axis=1), 1e-06)
    # S: steer the linear array to a fixed +1 sample/element projected delay.
    beam = sum((x[:, k, k:k + 4080] for k in range(4))) / 2
    en = (beam * beam).reshape(len(x), 255, 16).sum(2)
    spatial = np.partition(en, -4, axis=1)[:, -4:].mean(1)
    spatial = spatial / np.maximum(en[:, :32].mean(1), 1e-06)
    f, w, t = _basic(x).T
    # Extra features restricted to the common noise-only prefix.
    pre = x[:, :, :512]
    power = np.mean(pre ** 2, axis=(1, 2))
    color = (pre[:, :, :-1] * pre[:, :, 1:]).mean((1, 2)) / np.maximum(power, 1e-08)
    return np.column_stack((amp, f, w, spatial, t, power, color))


def comb(x):
    power = (x * x).reshape(len(x), 512, 8).sum(-1)
    amp = np.minimum(3, np.sqrt(power / np.maximum(power.mean(1)[:, None], 1e-10)))
    v = np.maximum.reduce([amp[:, j:j + 510] for j in range(3)])
    best = np.zeros(len(x))
    for pace in (63, 64, 65):
        seq = np.stack([v[:, 76 + j * pace:181 + j * pace] for j in range(5)])
        best = np.maximum(best, (seq.sum(0, dtype=float) - seq.min(0)).max(1) / 4)
    return best


U = np.arange(-9, 10)
W = 2 * np.pi * 3400 / 16000
KERNEL = np.exp(-0.5 * (U / 3.5) ** 2 + 1j * (W * U + 0.012 * U ** 2))
KERNEL *= np.sqrt(2) / np.linalg.norm(KERNEL)
J = np.arange(5)
T = np.arange(548, 1790)


def paired(x):
    rms = np.sqrt(np.mean(x[:, :, :512] ** 2, axis=(1, 2), keepdims=True))
    z = x / np.maximum(rms, 1e-10)
    r = correlate1d(z, KERNEL.real, axis=-1) + 1j * correlate1d(z, KERNEL.imag, axis=-1)
    r = r[:, :, 8:4088]
    power = np.sqrt(np.sum(abs(r) ** 2, axis=1))
    row = np.arange(len(x))
    train = maximum_filter1d(power, 29)[:, T[:, None] + 512 * J]
    peak = np.sort(train, axis=2)[:, :, 1:].sum(axis=2, dtype=np.float64)
    start = T[peak.argmax(axis=1)]
    other = np.abs((T - start[:, None] + 256) % 512 - 256) > 54
    out = [peak.max(axis=1), (peak * other).max(axis=1)]
    coarse = start[:, None] + 512 * J
    nearby = coarse[:, :, None] + np.arange(-24, 25)
    centers = coarse - 24 + power[row[:, None, None], nearby].argmax(axis=2)
    v = r[row[:, None], :, centers]
    v /= np.maximum(np.linalg.norm(v, axis=2, keepdims=True), 1e-07)
    for lag, delta, width in [(0, np.arange(25, 380), 5), (-1.9, np.arange(-90, 76), 9)]:
        indices = centers[:, :, None] + delta - 3 * J[:, None]
        wave = r[row[:, None, None], :, indices.clip(0, r.shape[2] - 1)]
        steering = np.conj(v) * np.exp(1j * lag * W * np.arange(4))
        beam = np.einsum('bjk,bjtk->bjt', steering, wave)
        score = maximum_filter1d(abs(beam), width, axis=2)
        if lag:
            score = score[:, :, np.abs(delta - 6) > 25]
        out.append(np.sort(score, axis=1)[:, 1:, :].sum(axis=1, dtype=np.float64).max(axis=1))
    return np.column_stack(out)


def features(x):
    beam = sum((x[:, k, k:k + 4080] for k in range(4))) / 2
    joint = comb(np.pad(beam, ((0, 0), (0, 16))))
    return np.column_stack((predict(x), joint, paired(x)))
