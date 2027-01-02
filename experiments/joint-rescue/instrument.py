"""Fresh virtual arrays. An independent reference direction is set before any sound."""
import numpy as np
from scipy.signal import lfilter


MODES = 'clean weak loud echo rival loss motion clocks mix'.split()
RATE = 16000
NS = 4096
MICS = np.array([[1.0, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]]) * 0.385 / np.sqrt(8.0)
SCALE = RATE / 1500.0
STATES = {'P': 105663, 'D2': 271600, 'N': 156384, 'V': 529183}
LEVEL = np.arange(-22, 23)


def unit(v):
    return v / np.linalg.norm(v)


def synth(tag, m, i, mutate=None, *, rival_offsets=None):
    """Return two waveforms, commanded delays, and metadata (never a predictor)."""
    if rival_offsets is not None:
        shift = np.asarray(rival_offsets)
        if (m not in (4, 8) or shift.shape != (5,) or shift.dtype.kind not in 'iu'
                or int(shift.min()) < -60 or int(shift.max()) > 60):
            raise ValueError('Need a competitor and five integer offsets in [-60, 60]')
    rng = np.random.default_rng([STATES[tag], 8028, m, i])
    r = rng.uniform
    u = unit(rng.standard_normal(3))
    v = unit(np.cross(u, rng.standard_normal(3)))
    tau = MICS @ u * SCALE
    changed = tag == 'V'
    flex = changed or (tag in ('P', 'D2') and r() < 0.5)
    # Strictly a simulated geometry. In V a modest nominal steering error.
    theta = r(-0.22, 0.22) if changed else r(-0.08, 0.08)
    mv = r(-0.09, 0.09) if m in (6, 8) else 0
    direct = np.array([unit(u + (theta + (j - 2) * mv) * v) for j in range(5)])
    phi = r(-0.42, 0.42) if changed else r(-0.18, 0.18)
    # Consume the same phi draw on all matched angle variants.
    rival = (unit(-u + phi * v) if mutate is None else
             unit(u * np.cos(np.deg2rad(mutate)) + v * np.sin(np.deg2rad(mutate))))
    level = r(0.85, 1.15) * (1.75 if m in (2, 8) else 1)
    noise = rng.standard_normal((4, NS), dtype=np.float32)
    a = r(0.06, 0.5)
    x = level * lfilter([np.sqrt(1 - a * a)], [1.0, -a], noise, axis=1).astype('f')
    x += r(0.05, 0.35) * np.sin(r(0.15, 1.9) * np.arange(NS) + r(-np.pi, np.pi, (4, 1)))
    gain = r(0.78, 1.22, 4)
    if m in (2, 8):
        for j in range(16):
            x[rng.integers(4), rng.integers(NS)] += r(-13, 13)
    if changed:
        x += r(0.1, 0.3) * rng.standard_normal((1, NS))
    # Time drift in sample units at the far end of the window.
    drift = r(-1, 1, 4) * (2.2 if changed else 1.5) if m in (7, 8) else np.zeros(4)
    if flex:
        gaps = rng.integers(391, 789, 4)
    else:
        gaps = rng.integers(502, 523, 4)
    t0 = int(rng.integers(160, NS - 400 - int(gaps.sum())))
    times = t0 + np.r_[0, np.cumsum(gaps)]
    f = r(2450, 4550) if changed else r(2750, 4060)
    width = r(2.5, 4.7)
    chirp = r(-0.016, 0.016)

    def pulse(y, time, position, amp, phase):
        if time + LEVEL[0] < 0 or time + LEVEL[-1] >= NS:
            raise ValueError('Pulse outside the recording window')
        delta = MICS @ position * SCALE + drift * time / NS
        t = LEVEL - delta[:, None]
        envelope = np.exp(-0.5 * (t / (width * np.where(t <= 0, 0.84, 1.15))) ** 2)
        y[:, time + LEVEL] += gain[:, None] * amp * envelope * np.cos(2 * np.pi * f / RATE * t + phase + chirp * t * t)
    if m in (4, 8):
        dt = rng.integers(-78, 79)
        tempo = rng.integers(-7, 8)
        for j, t in enumerate(times):
            margin = 0 if rival_offsets is None else int(shift[j])
            pulse(x, t + dt + j * tempo + margin, rival, r(3.3, 5.3), r(-1, 1))
    # Same primary background in both cases. Random negative distractor from
    # a different bearing, at the same times as the true train in the positive.
    alt = bool(r() < 0.4)
    y = x.copy()
    amp = (r(1.7, 2.7) if i % 2 == 0 else r(3.4, 5.0)) * (0.62 if m in (1, 8) else 1)
    lost = int(rng.integers(5)) if m in (5, 8) else -1
    echo = rng.integers(70, 278)
    refl = m == 3 or (m == 8 and r() < 0.5)
    # Specular reflection across a virtual horizontal plane; no real paths.
    for j, t in enumerate(times):
        power = amp * r(0.85, 1.15)
        phase = r(-0.8, 0.8)
        for z, vec in [(x, rival), (y, direct[j])] if alt else [(y, direct[j])]:
            pulse(z, t, vec, power, phase)
            if refl:
                pulse(z, t + echo, vec * np.array([1.0, 1.0, -1.0]), -0.72 * power, phase)
    if lost >= 0:
        t = times[lost]
        x[:, t - 30:t + 31] = 0
        y[:, t - 30:t + 31] = 0
    return (np.stack((x, y)), tau, np.array([int(alt), int(flex), t0, int(gaps.sum()), int(refl)]))


if __name__ == '__main__':
    from itertools import combinations
    for i, j in combinations(range(4), 2):
        assert np.isclose(np.linalg.norm(MICS[i] - MICS[j]), 0.385)
    for m in range(9):
        x, t, meta = synth('P', m, 1)
        assert np.isclose(t.sum(), 0) and np.isclose(np.linalg.norm(t), 0.385 * SCALE / np.sqrt(2))
        assert np.isfinite(x).all() and (x[0] != x[1]).any()
    print('instrument geometry and all modes OK')
