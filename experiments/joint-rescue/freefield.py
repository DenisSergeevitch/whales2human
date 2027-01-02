"""T-4992. Paired rival interventions, derived from instrument.synth (mode 8)."""
import numpy as np
from scipy.signal import lfilter
from instrument import LEVEL, MICS, NS, RATE, SCALE, STATES, unit

ARMS = ('free', 'linked', 'side', 'silent', 'same', 'double')


def shape(r, wide):
    return (r(2450, 4550) if wide else r(2750, 4060),
            r(2.5, 4.7), r(-0.016, 0.016))


def schedule(rng, wide):
    gaps = rng.integers(391, 789, 4) if wide else rng.integers(502, 523, 4)
    t = int(rng.integers(160, NS-400-int(gaps.sum())))
    return t + np.r_[0, np.cumsum(gaps)]


def draw(tag, i, arm='free', *, diagnostics=False):
    """Emit background and target windows. Only waveform and command enter a model."""
    if tag not in ('N', 'V') or arm not in ARMS:
        raise ValueError('Unknown panel or intervention')
    def stream(k):
        return np.random.default_rng([STATES[tag], 782931, i, k])
    rng = stream(0)
    r = rng.uniform
    wide = tag == 'V'
    u = unit(rng.standard_normal(3))
    v = unit(np.cross(u, rng.standard_normal(3)))
    tau = MICS @ u * SCALE
    theta = r(-.22, .22) if wide else r(-.08, .08)
    mv = r(-.09, .09)
    direct = [unit(u + (theta+(j-2)*mv)*v) for j in range(5)]
    level = r(.85, 1.15)*1.75
    noise = rng.standard_normal((4, NS), dtype=np.float32)
    a = r(.06, .5)
    x = level * lfilter([np.sqrt(1-a*a)], [1., -a], noise, axis=1).astype('f')
    x += r(.05, .35)*np.sin(r(.15, 1.9)*np.arange(NS)+r(-np.pi, np.pi, (4, 1)))
    gain = r(.78, 1.22, 4)
    for _ in range(16):
        x[rng.integers(4), rng.integers(NS)] += r(-13, 13)
    if wide:
        x += r(.1, .3)*rng.standard_normal((1, NS))
    drift = r(-1, 1, 4)*(2.2 if wide else 1.5)
    times = schedule(rng, wide)
    form = shape(r, wide)
    alt = bool(r() < .4)
    # The optional background replacement is fixed across all interventions.
    replace = unit(stream(1).standard_normal(3))
    amp = (r(1.7, 2.7) if i % 2 == 0 else r(3.4, 5.0))*.62
    lost = int(rng.integers(5))
    echo, refl = rng.integers(70, 278), bool(r() < .5)

    def pulse(y, time, position, power, phase, waveform):
        f, width, chirp = waveform
        if time+LEVEL[0] < 0 or time+LEVEL[-1] >= NS:
            raise ValueError('Pulse outside the recording window')
        delta = MICS @ position * SCALE + drift * time / NS
        t = LEVEL - delta[:, None]
        env = np.exp(-.5 * (t / (width*np.where(t <= 0, .84, 1.15))) ** 2)
        y[:, time+LEVEL] += gain[:, None]*power*env*np.cos(
            2*np.pi*f/RATE*t + phase + chirp*t*t)

    rivals = []
    for k in range(1 + int(arm == 'double')):
        b = stream(10+k)
        bearing = unit(b.standard_normal(3))
        # Even in N, the competitor uses the wider spacing and frequency law.
        clock, wave = schedule(b, True), shape(b.uniform, True)
        if arm == 'linked':
            offsets = stream(12).integers(-78, 79) + np.arange(5)*stream(13).integers(-7, 8)
            clock = times + offsets
        if arm == 'side':
            bearing = unit(u + v)
        if arm == 'same':
            wave = form
        rivals.append((bearing, clock, wave))
        if arm != 'silent':
            for t in clock:
                pulse(x, t, bearing, b.uniform(3.3, 5.3), b.uniform(-1, 1), wave)

    y = x.copy()
    for j, t in enumerate(times):
        power, phase = amp*r(.85, 1.15), r(-.8, .8)
        if j == lost:
            continue  # Omit an emission. No visible zeros and no cut in the rival.
        for z, vec in ([(x, replace), (y, direct[j])] if alt else [(y, direct[j])]):
            pulse(z, t, vec, power, phase, form)
            if refl:
                pulse(z, t+echo, vec*np.array([1., 1., -1.]), -.72*power, phase, form)
    pair = np.stack((x, y))
    if diagnostics:
        return pair, tau, (alt, replace, times, form, lost, rivals, refl, u)
    return pair, tau, int(alt)
