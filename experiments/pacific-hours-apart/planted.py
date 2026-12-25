"""Made-up clicks with a known spacing of the pulses in made-up noise: what does scan.spacing read?   python3 -I planted.py"""
import importlib.util
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location("scan", Path(__file__).resolve().parent / "scan.py")
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)
SR, rng = 10000, np.random.default_rng(1)


def train(ms, db, echo=None, n=20):
    """20 s of noise with a click every 0.55 s: three pulses `ms` apart, 5 dB weaker each; perhaps a bottom echo after `echo` ms"""
    x, T = rng.normal(size=n * SR), np.arange(0.4, n - .5, .55) + rng.normal(0, .01, int(np.ceil((n - .9) / .55)))
    s = C.S.sosfiltfilt(C.S.SOS, x).std()
    tt = np.arange(-30, 300) / SR
    for t in T:
        f, a = rng.uniform(2600, 3400), s * 10 ** ((db + rng.normal(0, 2)) / 20) * 1.6
        p = [(k * ms / 1e3, 10 ** (-5 * k / 20)) for k in range(3)]
        if echo:
            p += [(d + echo / 1e3, .6 * g) for d, g in p]
        i, o = int(t * SR), (t * SR) % 1 / SR
        for d, g in p:
            u = tt - d - o
            x[i - 30:i + 300] += a * g * np.exp(-(u / .00012) ** 2) * np.cos(2 * np.pi * f * u)
    return x


print("spacing ms | level (peak over noise, made-up units) | bottom echo ms | read at all | clear | of the clear within 0.15 ms")
for echo in (None, 4.0, 9.0):
    for db in (20, 26, 32):
        n = c = ok = 0
        for k in range(60):
            ms = rng.uniform(2.6, 5.5)
            x = train(ms, db, echo)
            q, _, _ = C.S.pace(x)
            v = C.spacing(x, q[4]) if q else None
            if v:
                n += 1
                if v[1] > 5 and v[1] > 1.3 * v[2]:
                    c += 1
                    ok += abs(v[0] - ms) < .15
        print(f"2.6 to 5.5 | {db} | {echo or '-'} | {n}/60 | {c} | {ok}")
