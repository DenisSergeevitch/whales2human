"""Direct evaluations without decimation and without a rolling maximum filter."""
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import echo_free as ef
from instrument import synth
import numpy as np


def beams(x, tau):
    n = 4224
    w = np.fft.fftfreq(n)*2*np.pi
    steer = np.exp(1j*tau[:, None]*w)
    f = np.fft.fft(x.astype(float), n=n)
    c = (f*steer).sum(0)/2
    d = (f*steer.conj()).sum(0)/2
    response = np.mean(steer**2, axis=0)
    y = (c-d*response) / np.sqrt(np.maximum(.16, 1-abs(response)**2))
    ans = []
    for z in [c, d, y]:
        chan = []
        for freq in range(2500, 4501, 500):
            wt = np.exp(-.5*((w-2*np.pi*freq/16000)*3.65)**2)
            wt[(w < .4) | (w > 2.4)] = 0
            samples = abs(np.fft.ifft(z*wt)[:4096:4])*4
            rms = np.sqrt(np.median((samples*samples).reshape(64, -1).mean(1)))
            chan.append(samples/max(1e-8, rms))
        ans.append(chan)
    return np.array(ans)


def verify_path(z, lo, hi):
    # Enumerate placements of the longer gap, then all lengths at each step.
    def score(i, spans):
        values = i.copy()
        for span in spans:
            out = np.full_like(i, -1.e6)
            for g in range(span*lo, span*hi+1):
                out[g:] = np.maximum(out[g:], values[:-g] + i[g:])
            values = out
        return float(values.max())

    out = []
    for n in (2, 3):
        sims = [max(score(z[b], spans) for b in range(len(z)))
                for spans in product((1, 2), repeat=n) if spans.count(2) <= 1]
        out.extend([sims[0], max(sims)])
    return out


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    for tag in 'NV':
        for i in [0, 5001, 30001]:
            x, d, _ = synth(tag, 8, i)
            tau = np.stack((d, d))
            full = ef.extra(x, tau)
            for j in [0, 1]:
                a, b, c = beams(x[j], d)
                direct = np.asarray(ef._beams(x[j:j+1], tau[j:j+1]))[:, 0]
                np.testing.assert_allclose(direct, [a, b, c], atol=2.e-5, rtol=0)
                expected = []
                for z in (a-.65*b, c-.35*b, b-.65*a):
                    scores = np.clip(z[:, 32:944], 0., 4.5).reshape(5, -1, 4).max(2)
                    for lo, hi in [(30, 34), (23, 51)]:
                        expected.extend(verify_path(scores, lo, hi))
                np.testing.assert_allclose(full[j], expected, atol=4.e-5, rtol=0)
                np.testing.assert_array_equal(full[j], ef.extra(x[j:j+1], tau[j:j+1])[0])
    z = ef.extra(np.zeros((2, 4, 4096), 'f'), np.zeros((2, 4)))
    assert np.isfinite(z).all() and (z == 0).all()
    print('All features matched a full spectral inversion and a separate gap enumeration on twelve windows.')
