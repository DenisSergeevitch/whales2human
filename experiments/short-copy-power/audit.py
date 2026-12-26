"""Conditional calibration of date-level copy tests in simulated short trains."""
import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

from itertools import product
import numpy as np

REPS = 512
BLOCKS = (1, 2, 3, 1)
N_TIME = 128
J = np.arange(N_TIME) - 56
ENV = np.exp(-.5 * (J / 8.) ** 2)
FREQ = np.fft.rfftfreq(N_TIME, 1 / 16000)
BAND = (FREQ >= 2000) & (FREQ <= 7500)
TAPS = np.array([[.68, .24, .08], [.8, .15, .05]])
NAMES = ("similar", "copy", "half", "noisy", "sweep")


def unit(x):
    return x / np.linalg.norm(x, axis=-1, keepdims=True)


def jitter(rng, shape):
    z = rng.standard_normal((*shape, N_TIME)) * ENV
    return unit(np.fft.irfft(np.fft.rfft(z) * BAND))


def simulate(rng, n, condition):
    f = np.linspace(3200, 5200, n) if condition == 4 else np.full(n, 4200.)
    template = unit(np.cos(2 * np.pi * f[:, None] * J / 16000) * ENV)
    shape = (sum(BLOCKS), n)
    x, y = template + .65 * jitter(rng, (2, *shape))
    if condition in (1, 3):
        y = x
    if condition == 2:
        y = np.where(rng.random((*shape, 1)) < .5, x, y)
    out = np.zeros((2, *shape, N_TIME))
    for lag, tap in enumerate(TAPS.T):
        out[..., lag:] -= tap[:, None, None, None] * y[..., :N_TIME-lag]
    amp = 1.5 if condition == 3 else .5
    return x + amp * jitter(rng, out.shape[:-1]), out + amp * jitter(rng, out.shape[:-1])


def timing(n):
    first = (2 + 5 * np.arange(n)) * 1000
    second = first + 200
    delta = second[None, :] - first[:, None]
    # Both clocks agree. Times and eligibility are fixed through rotations.
    paired = (delta >= 20) & (delta <= 1250)
    assert np.array_equal(paired, np.eye(n, dtype=bool))
    assert np.ptp(delta[paired]) < 30
    assert len(np.unique(first // 10000)) >= 3 and n >= 8
    return np.where(paired)


def spectrum(x):
    z = abs(np.fft.rfft(x)[..., BAND])
    return unit(z - np.mean(z, axis=-1, keepdims=True))


def multiply(x, y):
    return x @ y.swapaxes(-1, -2)


def scores(x, y):
    n = x.shape[-2]
    i, k = timing(n)
    j = (k[None, :] + np.arange(n)[:, None]) % n
    mag = multiply(spectrum(x), spectrum(y))[..., i, j]
    a, b = unit(x), unit(y)
    candidates = []
    for lag in range(-2, 3):
        off, rev = max(0, lag), max(0, -lag)
        cross = multiply(a[..., off:N_TIME-rev], b[..., rev:N_TIME-off])[..., i, j]
        candidates.extend([mag + cross, mag - cross])
    # axis order after the median: sign-and-lag choice, receiver, minute, rotation
    return .5 * np.max(np.median(np.stack(candidates), axis=-1), axis=0)


def aggregate(by_minute):
    by_block = np.stack([part.mean(axis=1) for part in np.split(
        by_minute, np.cumsum(BLOCKS)[:-1], axis=1)], axis=1)
    a, b, c, d = by_block.transpose(1, 0, 2)
    table = (a[:, :, None, None, None] + b[:, None, :, None, None] +
             c[:, None, None, :, None] + d[:, None, None, None, :]) / 4
    common = by_block.mean(axis=1).min(axis=0)
    return table.min(axis=0).ravel(), common


def rank_test(s):
    p = np.mean(s >= s[0] - 1e-12)
    gain = s[0] - np.median(s[1:])
    return p <= .05 and gain >= .05, p <= .05, gain


def wilson(hits):
    z = 1.959963984540054
    p = hits / REPS
    c = p + z**2 / (2 * REPS)
    w = z * np.sqrt((p * (1 - p) + z**2 / (4 * REPS)) / REPS)
    return (c-w) / (1 + z**2 / REPS), (c+w) / (1 + z**2 / REPS)


def controls(n):
    rng = np.random.default_rng(119)
    x, y = simulate(rng, n, 2)
    np.testing.assert_allclose(scores(x, -x)[..., 0], 1., atol=1e-12, rtol=0)
    fast = scores(x, y)
    # Explicitly reorder the second waveforms, recompute each sign and
    # alignment, then enumerate the Cartesian product with a Python loop.
    slow = np.zeros_like(fast)
    sx, sy = spectrum(x), spectrum(y)
    for r in range(n):
        idx = (np.arange(n) + r) % n
        mag = np.sum(sx * sy[:, :, idx], axis=-1)
        options = []
        for shift in range(-2, 3):
            padded = np.pad(unit(y)[:, :, idx], [(0, 0)]*3 + [(2, 2)])
            cc = (unit(x) * padded[..., 2-shift:2-shift+N_TIME]).sum(axis=-1)
            for sign in (1, -1):
                options.append(np.median((mag + sign * cc) / 2, axis=-1))
        slow[..., r] = np.max(options, axis=0)
    np.testing.assert_allclose(fast, slow, atol=1e-12, rtol=0)
    brute = []
    for shifts in product(range(n), repeat=4):
        a, b, c, d = shifts
        brute.append(np.min((slow[:, 0, a] + slow[:, 1:3, b].mean(axis=1) +
                             slow[:, 3:6, c].mean(axis=1) + slow[:, 6, d]) / 4))
    all_scores, same = aggregate(fast)
    np.testing.assert_allclose(all_scores, brute, atol=1e-12, rtol=0)
    np.testing.assert_allclose(same, brute[::(n**4-1)//(n-1)], atol=1e-12, rtol=0)
    print(f"n={n} assignments={len(brute)} synchronized={len(same)}"
          " sign, shift, minute and assignment checks passed")


def run(n, condition):
    rng = np.random.Generator(np.random.PCG64(11700 + 10*n + condition))
    flags = ranks = sync = 0
    gains = []
    for _ in range(REPS):
        full, common = aggregate(scores(*simulate(rng, n, condition)))
        hit, rank, gain = rank_test(full)
        flags += int(hit)
        ranks += int(rank)
        sync += int(rank_test(common)[0])
        gains.append(gain)
    assert sync == 0
    low, high = wilson(flags)
    print(n, NAMES[condition], REPS, ranks, flags, f"{flags/REPS:.4f}",
          f"{low:.4f}", f"{high:.4f}", f"{np.median(gains):.4f}", sync, flush=True)
    return flags / REPS


if __name__ == "__main__":
    for n in (8, 10):
        controls(n)
    print("n scenario panels rank_only flags fraction Wilson_low Wilson_high median_gain sync_flags")
    for n in (8, 10):
        rates = [run(n, i) for i in range(len(NAMES))]
        print(n, "stationary gate", rates[0] <= .075 and rates[1] >= .8,
              "drift gate", rates[4] <= .075)
